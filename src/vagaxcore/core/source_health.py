"""Per-source coverage, failure, rate-limit, and field-drop health reporting."""
from __future__ import annotations

import importlib.util
import re
import unicodedata
from collections import Counter
from collections.abc import Callable
from datetime import UTC, datetime, tzinfo
from pathlib import Path
from typing import Any

from vagaxcore.core.storage import read_json, write_json

SOURCE_KEY_BY_LABEL: dict[str, str] = {
    "Gupy": "gupy",
    "Sólides": "solides",
    "Solides": "solides",
    "Quickin": "quickin",
    "Indeed BR": "indeed",
    "Indeed": "indeed",
    "Glassdoor": "glassdoor",
    "Catho": "catho",
    "LinkedIn": "linkedin_public",
    "LinkedIn público": "linkedin_public",
    "LinkedIn Posts": "linkedin_posts",
    "ProgramaThor": "programathor",
    "Trampos.co": "trampos",
    "MeuHome": "meuhome",
}

SOURCE_LABEL_BY_KEY: dict[str, str] = {
    "gupy": "Gupy",
    "solides": "Sólides",
    "quickin": "Quickin",
    "indeed": "Indeed BR",
    "glassdoor": "Glassdoor",
    "catho": "Catho",
    "linkedin_public": "LinkedIn público",
    "linkedin_posts": "LinkedIn Posts",
    "programathor": "ProgramaThor",
    "trampos": "Trampos.co",
    "meuhome": "MeuHome",
}

STATUS_PRESENTATION: dict[str, tuple[str, str]] = {
    "fresh": ("Coleta nova", "badge-good"),
    "ok": ("Coleta nova", "badge-good"),
    "cached": ("Do cache", "badge-info"),
    "partial": ("Parcial", "badge-warn"),
    "stale": ("Cache antigo", "badge-warn"),
    "unavailable": ("Indisponível", "badge-bad"),
    "error": ("Erro na coleta", "badge-bad"),
    "skipped": ("Pulada", "badge-info"),
}

OPTIONAL_EXTRA_BY_KEY: dict[str, dict[str, str]] = {
    "indeed": {
        "package": "python-jobspy",
        "module": "jobspy",
        "extra": "boards",
        "install_command": "uv sync --extra boards",
    },
    "glassdoor": {
        "package": "python-jobspy",
        "module": "jobspy",
        "extra": "boards",
        "install_command": "uv sync --extra boards",
    },
}

_EXPIRY_DROP_REASON = "Fora da janela de dias configurada"


def _slug_label(label: str) -> str:
    folded = unicodedata.normalize("NFKD", label).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "_", folded).strip("_")


def _source_key(label: object) -> str:
    text = str(label or "").strip()
    if not text:
        return ""
    return SOURCE_KEY_BY_LABEL.get(text) or _slug_label(text)


def source_label(key: str) -> str:
    """Return the human-readable Portuguese name for a source key."""
    return SOURCE_LABEL_BY_KEY.get(key) or key.replace("_", " ").strip().title()


def status_label(status: str) -> str:
    """Return the Portuguese label for a machine-readable source status."""
    return STATUS_PRESENTATION.get(status, (status or "Desconhecido", "badge-info"))[0]


def _is_real_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _group_by_source(items: list[dict[str, Any]] | None) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for item in items or []:
        if not isinstance(item, dict):
            continue
        key = _source_key(item.get("source"))
        if key:
            grouped.setdefault(key, []).append(item)
    return grouped


def _top_drop(items: list[dict[str, Any]]) -> tuple[str, int]:
    if not items:
        return "", 0
    counts = Counter(str(d.get("reason") or "Outros") for d in items)
    return min(counts.items(), key=lambda kv: (-kv[1], kv[0].casefold()))


def _pct(part: int, total: int) -> float:
    return round((part / total) * 100, 1) if total > 0 else 0.0


def build_source_health(
    jobs: list[dict[str, Any]],
    raw_health: list[dict[str, Any]] | None,
    *,
    site_stats: dict[str, dict[str, Any]] | None = None,
    previous: dict[str, Any] | None = None,
    now: datetime | None = None,
    dropped: list[dict[str, Any]] | None = None,
    raw_jobs: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Compute per-source field coverage and emit actionable alerts."""
    now = now or datetime.now(UTC)
    grouped = _group_by_source(jobs)
    dropped_by_key = _group_by_source(dropped)
    raw_jobs_by_key = _group_by_source(raw_jobs)

    raw_by_key = {
        str(entry.get("source")): dict(entry)
        for entry in (raw_health or [])
        if isinstance(entry, dict) and entry.get("source")
    }
    stats_by_key = dict(site_stats or {})
    prev_sources = (previous or {}).get("sources") if isinstance(previous, dict) else {}
    if not isinstance(prev_sources, dict):
        prev_sources = {}

    keys = sorted(set(grouped) | set(raw_by_key) | set(stats_by_key) | set(dropped_by_key) | set(raw_jobs_by_key))
    sources: dict[str, dict[str, Any]] = {}
    alerts: list[dict[str, Any]] = []

    for key in keys:
        label = source_label(key)
        items = grouped.get(key, [])
        count = len(items)
        raw_entry = raw_by_key.get(key, {})
        stats = stats_by_key.get(key) or {}
        coverage = {
            "modality_pct": _pct(sum(1 for j in items if str(j.get("modality") or "").strip()), count),
            "verified_date_pct": _pct(sum(1 for j in items if j.get("freshness_date")), count),
            "deadline_pct": _pct(sum(1 for j in items if str(j.get("deadline") or "").strip()), count),
            "description_pct": _pct(
                sum(1 for j in items if len(str(j.get("description") or "").strip()) >= 200),
                count,
            ),
        }
        status = str(raw_entry.get("status") or "ok")
        searches = int(stats.get("searches") or stats.get("planned") or 0)
        failed = int(stats.get("failed") or 0)
        rate_limited = int(stats.get("rate_limited") or stats.get("blocks") or 0)

        if rate_limited > 0:
            if status in ("fresh", "ok"):
                status = "partial"
            alerts.append({
                "source": key,
                "kind": "rate_limit",
                "message": f"{label}: {rate_limited} bloqueio(s) ou limite de taxa (HTTP 429/403).",
            })
        elif searches > 0 and failed / searches >= 0.5:
            if status in ("fresh", "ok"):
                status = "partial"
            alerts.append({
                "source": key,
                "kind": "partial_failure",
                "message": f"{label}: {failed}/{searches} buscas falharam.",
            })

        if status in ("stale", "unavailable", "error"):
            alerts.append({
                "source": key,
                "kind": "unavailable",
                "message": f"{label}: fonte indisponível ou usando cache antigo ({status_label(status)}).",
            })

        prev = prev_sources.get(key) or {}
        prev_count = int(prev.get("count") or 0)
        prev_mod = float((prev.get("coverage") or {}).get("modality_pct") or 0.0)
        if prev_count >= 5 and count >= 5 and prev_mod >= 50.0 and coverage["modality_pct"] <= 15.0:
            alerts.append({
                "source": key,
                "kind": "field_drop",
                "field": "modality",
                "message": f"{label}: cobertura de modalidade caiu de {prev_mod}% para {coverage['modality_pct']}%.",
            })

        entry: dict[str, Any] = {
            "status": status,
            "count": count,
            "coverage": coverage,
        }
        found: int | None
        if _is_real_int(raw_entry.get("count")):
            found = max(int(raw_entry["count"]), count)
        elif raw_jobs is not None:
            found = max(len(raw_jobs_by_key.get(key, [])), count)
        elif dropped is not None:
            found = count + len(dropped_by_key.get(key, []))
        else:
            found = None
        if found is not None:
            entry["found"] = found

        if dropped is not None:
            dropped_items = dropped_by_key.get(key, [])
            entry["dropped"] = len(dropped_items)
            if dropped_items:
                reason, reason_count = _top_drop(dropped_items)
                entry["top_drop_reason"] = reason
                entry["top_drop_count"] = reason_count

        if raw_entry.get("missing_dependency"):
            entry["missing_dependency"] = str(raw_entry["missing_dependency"])

        if stats:
            entry["stats"] = dict(stats)
        sources[key] = entry

    return {
        "checked_at": now.isoformat(timespec="seconds"),
        "sources": sources,
        "alerts": alerts,
    }


def last_collection(report: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    """Status, original counts, and request stats of each source in a saved report."""
    sources = report.get("sources")
    known = {key: entry for key, entry in sources.items() if isinstance(entry, dict)} if isinstance(sources, dict) else {}
    raw_entries: list[dict[str, Any]] = []
    for key, entry in known.items():
        item: dict[str, Any] = {"source": key, "status": entry.get("status")}
        if _is_real_int(entry.get("found")):
            item["count"] = int(entry["found"])
        if entry.get("missing_dependency"):
            item["missing_dependency"] = str(entry["missing_dependency"])
        raw_entries.append(item)
    return (
        raw_entries,
        {key: entry["stats"] for key, entry in known.items() if isinstance(entry.get("stats"), dict)},
    )


def format_checked_at(raw: object, *, local_tz: tzinfo | None = None) -> str:
    """Format an ISO-8601 collection timestamp as ``Coleta de DD/MM/AAAA às HH:MM``."""
    text = str(raw or "").strip()
    if not text:
        return ""
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return ""
    if dt.tzinfo is not None:
        dt = dt.astimezone(local_tz)
    return f"Coleta de {dt.strftime('%d/%m/%Y às %H:%M')}"


def _format_drop_label(reason: str, max_days: int) -> str:
    if reason == _EXPIRY_DROP_REASON and max_days > 0:
        unit = "dia" if max_days == 1 else "dias"
        return f"Fora do limite de {max_days} {unit}"
    return reason


def _has_module_default(module_name: str) -> bool:
    return importlib.util.find_spec(module_name) is not None


def present_source_health(
    report: dict[str, Any] | None,
    *,
    dropped: list[dict[str, Any]] | None = None,
    config: dict[str, Any] | None = None,
    has_module: Callable[[str], bool] | None = None,
    local_tz: tzinfo | None = None,
) -> dict[str, Any]:
    """Build display-ready Portuguese rows for the source health table on Mercado."""
    safe_report = report if isinstance(report, dict) else {}
    sources = safe_report.get("sources") if isinstance(safe_report.get("sources"), dict) else {}
    checked_at_label = format_checked_at(safe_report.get("checked_at"), local_tz=local_tz)
    module_checker = has_module or _has_module_default

    raw_max_days = ((config or {}).get("search") or {}).get("max_days")
    max_days = int(raw_max_days) if _is_real_int(raw_max_days) and int(raw_max_days) > 0 else 0
    dropped_by_key = _group_by_source(dropped) if dropped is not None else {}

    rows: list[dict[str, Any]] = []
    for key, raw_info in sources.items():
        if not isinstance(raw_info, dict):
            continue
        status = str(raw_info.get("status") or "ok")
        kept = int(raw_info.get("count") or 0)
        found = int(raw_info["found"]) if _is_real_int(raw_info.get("found")) else None

        if _is_real_int(raw_info.get("dropped")):
            dropped_count = int(raw_info["dropped"])
            top_reason = str(raw_info.get("top_drop_reason") or "")
            top_count = int(raw_info.get("top_drop_count") or 0)
        elif dropped is not None:
            dropped_items = dropped_by_key.get(key, [])
            dropped_count = len(dropped_items)
            top_reason, top_count = _top_drop(dropped_items)
            if found is None:
                found = kept + dropped_count
        else:
            dropped_count = 0
            top_reason = ""
            top_count = 0

        if dropped_count > 0 and not top_reason:
            top_reason = "Outros"
            top_count = dropped_count
        other_drops = max(0, dropped_count - top_count) if top_reason else 0
        dedup_only_count = found - kept if found is not None and dropped_count == 0 and found > kept else 0

        opt_spec = OPTIONAL_EXTRA_BY_KEY.get(key)
        is_missing_opt = bool(opt_spec) and (
            status == "skipped"
            or bool(raw_info.get("missing_dependency"))
            or (
                status == "unavailable"
                and kept == 0
                and (found or 0) == 0
                and not module_checker(opt_spec["module"])
            )
        )
        if is_missing_opt and opt_spec is not None:
            lbl, cls = "Pacote opcional", "badge-info"
            optional_dep: dict[str, str] | None = dict(opt_spec)
        else:
            lbl, cls = STATUS_PRESENTATION.get(status, (status or "Desconhecido", "badge-info"))
            optional_dep = None

        raw_cov = raw_info.get("coverage") if isinstance(raw_info.get("coverage"), dict) else {}
        coverage = {
            "modality_pct": float(raw_cov.get("modality_pct") or 0.0),
            "verified_date_pct": float(raw_cov.get("verified_date_pct") or 0.0),
            "deadline_pct": float(raw_cov.get("deadline_pct") or 0.0),
            "description_pct": float(raw_cov.get("description_pct") or 0.0),
        }

        rows.append({
            "key": key,
            "label": source_label(key),
            "status": status,
            "status_label": lbl,
            "status_cls": cls,
            "found": found,
            "kept": kept,
            "dropped": dropped_count,
            "top_drop_reason": top_reason,
            "top_drop_label": _format_drop_label(top_reason, max_days) if top_reason else "",
            "top_drop_count": top_count,
            "other_drops": other_drops,
            "dedup_only_count": dedup_only_count,
            "optional_dep": optional_dep,
            "coverage": coverage,
        })

    rows.sort(key=lambda row: row["label"].casefold())
    return {
        "checked_at_label": checked_at_label,
        "rows": rows,
    }


def load_source_health(path: Path) -> dict[str, Any]:
    """Load a persisted source health report or return an empty structure."""
    try:
        data = read_json(path, {})
        if isinstance(data, dict) and isinstance(data.get("sources"), dict) and isinstance(data.get("alerts"), list):
            return data
    except (OSError, ValueError, TypeError):
        pass
    return {"sources": {}, "alerts": []}


def save_source_health(report: dict[str, Any], path: Path) -> None:
    """Atomically save a source health report."""
    write_json(path, report)
