"""Pluggable job source registry (zero login, zero cookie scrapers)."""
from __future__ import annotations

from typing import Any

from vagascore.sources import (
    catho,
    glassdoor,
    gupy,
    indeed,
    linkedin_posts,
    linkedin_public,
    meuhome,
    programathor,
    quickin,
    solides,
    trampos,
)

CORE_SOURCES: dict[str, Any] = {
    "gupy": gupy,
    "solides": solides,
    "quickin": quickin,
    "indeed": indeed,
    "glassdoor": glassdoor,
    "catho": catho,
    "linkedin_public": linkedin_public,
    "programathor": programathor,
    "trampos": trampos,
    "meuhome": meuhome,
    "linkedin_posts": linkedin_posts,
}

_CUSTOM_SOURCES: dict[str, Any] = {}


def register_source(name: str, module: Any) -> None:
    """Register an external/domain-specific source plugin module exposing ``fetch(config)``."""
    if not name or not hasattr(module, "fetch"):
        raise ValueError("Source plugin must provide a non-empty name and a fetch(config) callable")
    _CUSTOM_SOURCES[name] = module


def get_sources(selected: list[str] | None = None) -> dict[str, Any]:
    """Return merged core + custom sources, optionally filtered by ``selected`` names."""
    merged = {**CORE_SOURCES, **_CUSTOM_SOURCES}
    if not selected:
        return merged
    allowed = {name.strip().lower() for name in selected if name.strip()}
    return {name: mod for name, mod in merged.items() if name.lower() in allowed}
