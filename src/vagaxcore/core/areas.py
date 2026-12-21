"""Pack-owned search areas and optional specialty preferences."""
from __future__ import annotations

import re
import unicodedata
from typing import Any


def areas_for_pack(pack: dict[str, Any]) -> list[dict[str, Any]]:
    """Return the area's public metadata and search vocabulary."""
    return [a for a in pack.get("areas", []) if isinstance(a, dict) and a.get("key")]


def resolve_selection(
    pack: dict[str, Any], area: str, specialty: str = "",
) -> tuple[dict[str, Any], dict[str, Any] | None]:
    """Validate both selections against the same server-owned pack."""
    chosen = next((a for a in areas_for_pack(pack) if a["key"] == area), None)
    if chosen is None:
        raise ValueError("Área inválida para o pacote selecionado.")
    preferred = next((s for s in chosen.get("specialties", []) if s["key"] == specialty), None)
    if specialty and preferred is None:
        raise ValueError("Especialidade inválida para a área selecionada.")
    return chosen, preferred


def active_area(config: dict[str, Any]) -> dict[str, Any] | None:
    """Keep legacy multi-track configurations unchanged until an area is saved."""
    key = (config.get("profile") or {}).get("selected_area")
    return next((a for a in areas_for_pack(config) if a["key"] == key), None)


def area_tracks(area: dict[str, Any]) -> list[str]:
    """Return all tracks searched, regardless of specialty preference."""
    return list(dict.fromkeys(t for s in area.get("specialties", []) for t in s.get("tracks", [])))


def infer_selection(pack: dict[str, Any], tracks: list[str]) -> tuple[str, str]:
    """Suggest a display selection only when legacy tracks identify one area."""
    selected = set(tracks)
    candidates = [
        a for a in areas_for_pack(pack)
        if selected and selected.issubset(set(a.get("tracks") or area_tracks(a)))
    ]
    if len(candidates) != 1:
        return "", ""
    area = candidates[0]
    specialties = [s for s in area.get("specialties", []) if set(s.get("tracks", [])) == selected]
    return area["key"], specialties[0]["key"] if len(specialties) == 1 else ""


def query_catalog(area: dict[str, Any]) -> dict[str, list[dict[str, str]]]:
    """Build bilingual searches for every specialty of the selected area."""
    pairs: list[dict[str, str]] = [
        q if isinstance(q, dict) else {"pt": str(q), "en": str(q)} for q in area.get("queries", [])
    ]
    for specialty in area.get("specialties", []):
        for query in specialty.get("queries", []):
            pair = query if isinstance(query, dict) else {"pt": str(query), "en": str(query)}
            if pair not in pairs:
                pairs.append(pair)
    return {
        "core": pairs,
        "internship": [
            {"pt": f"estágio {p['pt']}", "en": f"{p['en']} intern"} for p in pairs
        ],
    }


def _fold(text: str) -> str:
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().casefold()
    # "Engenheiro(a)" and "Engenheiro/a" are "engenheiro"; "full-stack" is "full stack".
    plain = re.sub(r"(?<=[a-z])(?:\s?\((?:a|o|as|os)\)|/(?:a|o|as|os)\b)", "", plain)
    return " ".join(plain.replace("-", " ").split())


def _terms(specialty: dict[str, Any]) -> list[str]:
    return [
        str(term)
        for query in specialty.get("queries", [])
        for term in (query.values() if isinstance(query, dict) else [query])
    ] + list(specialty.get("signals", []))


def _matches(text: str, terms: list[str]) -> list[str]:
    folded = _fold(text)
    return [
        term for term in terms
        if re.search(rf"(?<![a-z0-9]){re.escape(_fold(term))}(?![a-z0-9])", folded)
    ]


def _area_terms(area: dict[str, Any]) -> list[str]:
    return list(area.get("signals", [])) + [
        term for specialty in area.get("specialties", []) for term in _terms(specialty)
    ]


def title_evidence(job: dict[str, Any], area: dict[str, Any]) -> list[str]:
    """Return area terms in the title, including specialties the person did not select."""
    return list(dict.fromkeys(_matches(str(job.get("title") or ""), _area_terms(area))))


def body_evidence(job: dict[str, Any], area: dict[str, Any]) -> list[str]:
    """Return area terms in the description when they are enough to outweigh a silent title.

    One mention is usually an incidental requirement (SAP in an accounting job), so two distinct
    terms are needed. A title that names a role of another area always wins over the description.
    """
    if _matches(str(job.get("title") or ""), area.get("other_roles", [])):
        return []
    # Generic "design" in "design patterns" does not turn a backend job into Design.
    terms = [term for term in _area_terms(area) if _fold(term) != "design"]
    hits = {_fold(term): term for term in _matches(str(job.get("description") or ""), terms)}
    # "UX/UI" is one mention, not three.
    distinct = [
        term for key, term in hits.items()
        if not any(other != key and _matches(other, [key]) for other in hits)
    ]
    return distinct if len(distinct) >= 2 else []


def area_evidence(job: dict[str, Any], area: dict[str, Any]) -> list[str]:
    """Recognize the area by the title or, when it is silent, by the description."""
    return title_evidence(job, area) or body_evidence(job, area)


def specialty_matches(job: dict[str, Any], area: dict[str, Any]) -> set[str]:
    """Prefer role evidence in the title to incidental requirements in the body."""
    for text in (str(job.get("title") or ""), str(job.get("description") or "")):
        matches = [(s["key"], term) for s in area.get("specialties", []) for term in _matches(text, _terms(s))]
        if matches:
            # "UX researcher" is not evidence of a UX/UI designer specialization.
            return {
                key for key, term in matches
                if not any(
                    other != key and len(_fold(longer)) > len(_fold(term)) and _matches(longer, [term])
                    for other, longer in matches
                )
            }
    return set()
