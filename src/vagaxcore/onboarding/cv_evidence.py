"""Where each skill was used and at what level: read from the resume, confirmed by the person."""
from __future__ import annotations

from collections.abc import Iterable
from datetime import date
from typing import Any

from vagaxcore.onboarding.parsed_cv import (
    SNIPPET_CHARS,
    CvEntry,
    ParsedCV,
    SkillMention,
    _fold,
    months_in,
    skill_mentions,
)

PROOFS = ("experience", "project", "listed")  # Strongest first.
LEVELS = ("initial", "practical", "strong")
PRACTICAL_MONTHS = 6  # Our convention, not a market rule. The screen says so.
STRONG_MONTHS = 24

_PROOF_OF_SECTION = {"experience": "experience", "projects": "project", "certifications": "project"}


def _proof(mention: SkillMention) -> str:
    return _PROOF_OF_SECTION.get(mention.section, "listed")


def _level_from(months: int) -> str:
    if months >= STRONG_MONTHS:
        return "strong"
    if months >= PRACTICAL_MONTHS:
        return "practical"
    return "initial" if months else ""


def _last_year(entries: Iterable[CvEntry], today: date) -> int | None:
    years = [today.year if entry.current else entry.end.year for entry in entries if entry.current or entry.end]
    return max(years, default=None)


def _row(skill: str, mentions: list[SkillMention], today: date) -> dict[str, Any]:
    best = min(mentions, key=lambda mention: (PROOFS.index(_proof(mention)), not mention.snippet))
    jobs = {mention.entry for mention in mentions if mention.entry and mention.section == "experience"}
    months = months_in(jobs, today)
    written = max((m.declared_level for m in mentions if m.declared_level), key=LEVELS.index, default="")
    level = written or _level_from(months)
    return {
        "skill": skill,
        "proof": _proof(best),
        "level": level,
        "level_source": "written" if written else "time" if level else "",
        "months": months,
        "last_year": _last_year(jobs, today) if months else None,
        "place": best.entry.title[:SNIPPET_CHARS] if best.entry else "",
        "snippet": best.snippet.lstrip("-•*·▪– "),
        "source": "cv",
    }


def skill_evidence(cv: ParsedCV, pack: dict[str, Any], *, today: date | None = None) -> list[dict[str, Any]]:
    """Return one row per skill named in the resume, with its strongest proof."""
    today = today or date.today()
    by_skill: dict[str, list[SkillMention]] = {}
    for mention in skill_mentions(cv, pack):
        by_skill.setdefault(mention.skill, []).append(mention)
    return [_row(skill, mentions, today) for skill, mentions in by_skill.items()]


def _choice(value: Any, options: tuple[str, ...]) -> str:
    return value if isinstance(value, str) and value in options else ""


def _number(value: Any, limit: int) -> int:
    return value if type(value) is int and 0 < value <= limit else 0


def _text(value: Any) -> str:
    return " ".join(value.split())[:SNIPPET_CHARS] if isinstance(value, str) else ""


def clean_evidence(raw: Any, skills: Iterable[str]) -> list[dict[str, Any]]:
    """Keep the valid rows that belong to ``skills``. Accepts anything: it may come from an edited file."""
    names = {_fold(skill): skill for skill in skills}
    rows: dict[str, dict[str, Any]] = {}
    for item in raw if isinstance(raw, list) else []:
        key = _fold(item.get("skill")) if isinstance(item, dict) else ""
        if key not in names or key in rows:
            continue
        proof, level = _choice(item.get("proof"), PROOFS), _choice(item.get("level"), LEVELS)
        source = _choice(item.get("source"), ("cv", "person")) or "person"
        if not proof and not level and item.get("source") != "person":
            continue
        rows[key] = {
            "skill": names[key],
            "proof": proof,
            "level": level,
            "level_source": _choice(item.get("level_source"), ("written", "time")) if level else "",
            "months": _number(item.get("months"), 1200),
            "last_year": _number(item.get("last_year"), 2200) or None,
            "place": _text(item.get("place")),
            "snippet": _text(item.get("snippet")),
            "source": source,
        }
    return list(rows.values())
