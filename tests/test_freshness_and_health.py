from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

from vagaxcore.core import freshness, funnel_calibration, source_health
from vagaxcore.core.cache import SourceCache
from vagaxcore.core.runtime import OptionalDependencyError, collect_sources
from vagaxcore.pipeline import build_market_context, render_static_pages
from vagaxcore.web.server import create_app


def test_freshness_preserves_trusted_date_against_unverified_update(tmp_path: Path) -> None:
    obs_path = tmp_path / "first_seen.observations.json"
    now = datetime(2026, 12, 20, 12, 0, tzinfo=UTC)

    trusted_job = [
        {
            "id": "gupy_100",
            "source": "Gupy",
            "title": "Dev Backend Jr",
            "company": "Acme",
            "location": "São Paulo, SP",
            "modality": "remoto",
            "requisition_id": "100",
            "requisition_source": "Gupy",
            "url": "https://acme.gupy.io/job/100",
            "posted_at": "2026-12-18",
            "publication_evidence": {
                "value": "2026-12-18",
                "basis": "employer_publication",
                "confidence": "medium",
                "source": "Gupy API: publishedDate",
                "url": "https://acme.gupy.io/job/100",
            },
        }
    ]
    freshness.annotate(trusted_job, obs_path, now=now)
    assert trusted_job[0]["freshness_date"] == "2026-12-18"
    assert trusted_job[0]["publication_confidence"] == "medium"

    # Subsequent unverified listing must NOT overwrite trusted date.
    unverified_update = [
        {
            "id": "gupy_100",
            "source": "Gupy",
            "title": "Dev Backend Jr",
            "company": "Acme",
            "location": "São Paulo, SP",
            "modality": "remoto",
            "requisition_id": "100",
            "requisition_source": "Gupy",
            "url": "https://acme.gupy.io/job/100",
            "posted_at": "2026-12-20",
        }
    ]
    freshness.annotate(unverified_update, obs_path, now=now)
    assert unverified_update[0]["freshness_date"] == "2026-12-18"
    assert unverified_update[0]["publication_confidence"] == "medium"


def test_source_health_detects_rate_limit_and_modality_drop() -> None:
    prev = {
        "sources": {
            "gupy": {"count": 10, "coverage": {"modality_pct": 90.0}},
        }
    }
    jobs = [
        {"source": "Gupy", "modality": "", "description": "x" * 250}
        for _ in range(6)
    ]
    report = source_health.build_source_health(
        jobs,
        [{"source": "gupy", "status": "fresh"}],
        site_stats={"linkedin_public": {"planned": 10, "blocks": 2}},
        previous=prev,
    )
    kinds = {alert["kind"] for alert in report["alerts"]}
    assert "field_drop" in kinds
    assert "rate_limit" in kinds


def test_funnel_calibration_summarizes_frozen_evidence(tmp_path: Path) -> None:
    activity = tmp_path / "activity_log.jsonl"
    apps = tmp_path / "applications.json"
    rows = [
        {
            "action": "status",
            "job_id": "j1",
            "status": "applied",
            "at": "2026-12-19T10:00:00-03:00",
            "priority_evidence": {"freshness_date": "2026-12-18", "publication_confidence": "medium", "score": 80},
        },
        {
            "action": "status",
            "job_id": "j2",
            "status": "applied",
            "at": "2026-12-19T10:00:00-03:00",
            "priority_evidence": {"freshness_date": "2026-12-01", "publication_confidence": "low", "score": 65},
        },
    ]
    activity.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    apps.write_text(
        json.dumps({
            "j1": {"status": "interview", "history": [{"status": "applied"}, {"status": "interview"}]},
            "j2": {"status": "rejected", "history": [{"status": "applied"}, {"status": "rejected"}]},
            "j3": {"status": "applied", "history": [{"status": "applied"}]},
        }),
        encoding="utf-8",
    )
    summary = funnel_calibration.summarize(activity, apps)
    assert summary["with_frozen_evidence"] == 2
    assert summary["legacy_without_evidence"] == 1
    assert summary["by_age_bucket"]["0-3d"]["interviews"] == 1
    assert summary["by_age_bucket"]["8+d"]["rejected"] == 1


def test_collect_sources_marks_missing_optional_dependency_as_skipped_without_alerts(tmp_path: Path) -> None:
    def missing_fetch(_config):
        raise OptionalDependencyError("Indeed BR requer python-jobspy (uv sync --extra boards)")

    cfg = {"sources": {"indeed": {"enabled": True}}}
    rows = collect_sources(cfg, {"indeed": SimpleNamespace(fetch=missing_fetch)}, SourceCache(tmp_path / "cache"))
    assert rows == []
    assert cfg["_source_health"][0]["status"] == "skipped"
    assert "python-jobspy" in cfg["_source_health"][0]["missing_dependency"]

    report = source_health.build_source_health([], cfg["_source_health"])
    assert report["sources"]["indeed"]["status"] == "skipped"
    assert "python-jobspy" in report["sources"]["indeed"]["missing_dependency"]
    assert report["alerts"] == []


def test_source_health_tracks_found_kept_and_top_drop_reason() -> None:
    kept_jobs = [{"source": "Sólides", "modality": "remoto", "description": "x" * 250} for _ in range(52)]
    dropped = [
        {"source": "Sólides", "reason": "Fora da janela de dias configurada"}
        for _ in range(250)
    ] + [
        {"source": "Sólides", "reason": "Título fora da área configurada"}
        for _ in range(20)
    ]
    report = source_health.build_source_health(
        kept_jobs,
        [{"source": "solides", "status": "fresh", "count": 323}],
        dropped=dropped,
        now=datetime(2026, 12, 31, 15, 30, tzinfo=UTC),
    )
    sol = report["sources"]["solides"]
    assert sol["found"] == 323
    assert sol["count"] == 52
    assert sol["dropped"] == 270
    assert sol["top_drop_reason"] == "Fora da janela de dias configurada"
    assert sol["top_drop_count"] == 250

    raw_again, stats_again = source_health.last_collection(report)
    assert raw_again == [{"source": "solides", "status": "fresh", "count": 323}]
    assert stats_again == {}


def test_last_collection_preserves_found_and_missing_dependency_without_breaking_legacy() -> None:
    report = source_health.build_source_health(
        [],
        [
            {"source": "indeed", "status": "skipped", "count": 0, "missing_dependency": "requer python-jobspy"},
            {"source": "gupy", "status": "fresh"},
        ],
    )
    raw, _stats = source_health.last_collection(report)
    by_src = {entry["source"]: entry for entry in raw}
    assert by_src["indeed"] == {
        "source": "indeed",
        "status": "skipped",
        "count": 0,
        "missing_dependency": "requer python-jobspy",
    }
    assert by_src["gupy"] == {"source": "gupy", "status": "fresh"}


def test_present_source_health_formats_portuguese_labels_dates_and_optional_deps() -> None:
    br_tz = timezone(timedelta(hours=-3))
    report = {
        "checked_at": "2026-12-31T15:30:00+00:00",
        "sources": {
            "solides": {
                "status": "fresh",
                "count": 52,
                "found": 323,
                "dropped": 270,
                "top_drop_reason": "Fora da janela de dias configurada",
                "top_drop_count": 250,
                "coverage": {"modality_pct": 80.0, "verified_date_pct": 100.0, "deadline_pct": 0.0, "description_pct": 95.0},
            },
            "linkedin_public": {
                "status": "cached",
                "count": 10,
                "coverage": {"modality_pct": 50.0, "verified_date_pct": 20.0, "deadline_pct": 0.0, "description_pct": 100.0},
            },
            "indeed": {
                "status": "unavailable",
                "count": 0,
                "coverage": {"modality_pct": 0.0, "verified_date_pct": 0.0, "deadline_pct": 0.0, "description_pct": 0.0},
            },
            "glassdoor": {
                "status": "unavailable",
                "count": 0,
                "coverage": {"modality_pct": 0.0, "verified_date_pct": 0.0, "deadline_pct": 0.0, "description_pct": 0.0},
            },
            "catho": {
                "status": "stale",
                "count": 0,
                "coverage": {"modality_pct": 0.0, "verified_date_pct": 0.0, "deadline_pct": 0.0, "description_pct": 0.0},
            },
        },
        "alerts": [],
    }
    dropped = [{"source": "LinkedIn", "reason": "Título fora da área configurada"} for _ in range(4)]

    # When jobspy is missing, legacy unavailable Indeed/Glassdoor report optional package.
    view_missing = source_health.present_source_health(
        report,
        dropped=dropped,
        config={"search": {"max_days": 30}},
        has_module=lambda _mod: False,
        local_tz=br_tz,
    )
    assert view_missing["checked_at_label"] == "Coleta de 31/12/2026 às 12:30"
    rows = {r["key"]: r for r in view_missing["rows"]}
    assert [r["label"] for r in view_missing["rows"]] == [
        "Catho",
        "Glassdoor",
        "Indeed BR",
        "LinkedIn público",
        "Sólides",
    ]
    assert rows["solides"]["status_label"] == "Coleta nova"
    assert rows["solides"]["top_drop_label"] == "Fora do limite de 30 dias"
    assert rows["solides"]["other_drops"] == 20
    # Legacy linkedin_public entry falls back to dropped list.
    assert rows["linkedin_public"]["status_label"] == "Do cache"
    assert rows["linkedin_public"]["found"] == 14
    assert rows["linkedin_public"]["dropped"] == 4
    assert rows["linkedin_public"]["top_drop_count"] == 4
    assert rows["catho"]["status_label"] == "Cache antigo"
    assert rows["indeed"]["status_label"] == "Pacote opcional"
    assert rows["indeed"]["optional_dep"]["install_command"] == "uv sync --extra boards"
    assert rows["glassdoor"]["status_label"] == "Pacote opcional"

    # When jobspy IS installed, unavailable stays Indisponível.
    view_installed = source_health.present_source_health(
        report,
        config={"search": {"max_days": 30}},
        has_module=lambda _mod: True,
        local_tz=br_tz,
    )
    rows_inst = {r["key"]: r for r in view_installed["rows"]}
    assert rows_inst["indeed"]["status_label"] == "Indisponível"
    assert rows_inst["indeed"]["optional_dep"] is None


def test_mercado_static_and_flask_render_clarified_source_health_table(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(source_health, "_has_module_default", lambda _mod: False)
    jobs = [
        {
            "id": "j1",
            "source": "Sólides",
            "title": "Dev Jr",
            "company": "Acme",
            "location": "Remoto",
            "modality": "remoto",
            "description": "x" * 250,
            "score": 80,
            "is_recommended": True,
        }
    ]
    dropped = [
        {"source": "Sólides", "reason": "Fora da janela de dias configurada"},
        {"source": "LinkedIn", "reason": "<script>alert(1)</script>"},
    ]
    health = source_health.build_source_health(
        jobs,
        [
            {"source": "solides", "status": "fresh", "count": 2},
            {"source": "linkedin_public", "status": "cached", "count": 1},
            {"source": "indeed", "status": "skipped", "count": 0, "missing_dependency": "python-jobspy"},
            {"source": "catho", "status": "unavailable", "count": 0},
        ],
        dropped=dropped,
        now=datetime(2026, 12, 20, 15, 0, tzinfo=UTC),
    )
    config = {"search": {"max_days": 30}, "profile": {"display_name": "Teste"}}

    out_dir = tmp_path / "output"
    out_dir.mkdir()
    render_static_pages(out_dir, jobs, build_market_context(jobs, dropped, config), health, config, "20/12/2026 12:00", dropped=dropped)
    static_html = (out_dir / "mercado.html").read_text(encoding="utf-8")

    source_health.save_source_health(health, out_dir / "source_health.json")
    (out_dir / "jobs.json").write_text(json.dumps(jobs), encoding="utf-8")
    (out_dir / "dropped.json").write_text(json.dumps(dropped), encoding="utf-8")
    (tmp_path / "config.yml").write_text("search:\n  max_days: 30\n", encoding="utf-8")
    app = create_app(tmp_path)
    flask_html = app.test_client().get("/mercado").get_data(as_text=True)

    for html in (static_html, flask_html):
        assert "Coleta de 20/12/2026" in html
        assert "Descrição completa" in html
        assert "Descrição ≥200c" not in html
        assert "Sólides" in html
        assert "LinkedIn público" in html
        assert "Indeed BR" in html
        assert "Catho" in html
        assert "Coleta nova" in html
        assert "Do cache" in html
        assert "Pacote opcional" in html
        assert "Indisponível" in html
        assert "Fora do limite de 30 dias" in html
        assert "uv sync --extra boards" in html
        assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
        assert "<script>alert(1)</script>" not in html
        # Raw machine tokens must not appear inside table cells.
        table = html.split('<table class="source-health-table">', 1)[1].split("</table>", 1)[0]
        for raw_token in (">fresh<", ">cached<", ">stale<", ">unavailable<", ">linkedin_public<", ">solides<"):
            assert raw_token not in table
        # Zero-kept rows show "—" instead of misleading 0.0%.
        assert '<td class="num">—</td>' in table
