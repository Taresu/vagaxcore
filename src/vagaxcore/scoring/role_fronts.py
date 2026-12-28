"""Count the distinct fronts of work that one posting requires.

A front is a field that usually has its own person or team: offensive security,
a SOC, incident forensics, software development, design. Security is
multidisciplinary, so one or two fronts are normal. A posting whose required
items cover many of them describes a team, not a role, and that is worth a
warning before the candidate spends time on it.

Rules, all pack-owned under ``role_fronts``:
  - only the title and what the posting requires count; what it calls a plus does not;
  - words that only look like a front (``design patterns``) never count;
  - each front belongs to an ``area``; fronts from the posting's own area count 1 and
    fronts from other areas count ``other_weight`` (2), because a SOC analyst who also
    handles IAM and GRC is common, and one who also builds the frontend is not;
  - ``wide_at`` fronts give a neutral "broad posting" badge, a weighted score of
    ``alert_at`` a warning;
  - junior and internship postings warn at ``junior_at`` fronts, leadership one step later;
  - a posting that declares one person covers the field (``generalist_signals``, such as
    "first security hire") gets only the neutral badge: its breadth is the job, not a trick.

The Fit score never changes because of a front count.
"""
from __future__ import annotations

import re
import unicodedata
from functools import lru_cache
from typing import Any

from vagaxcore.scoring.optional_terms import split_requirements

DEFAULT_WIDE_AT = 3
DEFAULT_ALERT_AT = 6
DEFAULT_JUNIOR_AT = 3
DEFAULT_OTHER_WEIGHT = 2
LEADERSHIP_LEVELS = frozenset({"specialist"})
EARLY_LEVELS = frozenset({"junior", "misleading_junior", "internship"})


def _fold(text: str) -> str:
    plain = unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode().casefold()
    plain = re.sub(r"<[^<>]+>", " ", plain)
    return " ".join(plain.replace("-", " ").split())


@lru_cache(maxsize=4096)
def _pattern(term: str) -> re.Pattern[str]:
    words = [re.escape(word) for word in _fold(term).split()]
    return re.compile(rf"(?<![a-z0-9]){' '.join(words)}(?![a-z0-9])")


def _settings(config: dict[str, Any]) -> dict[str, Any]:
    value = config.get("role_fronts")
    return value if isinstance(value, dict) else {}


def _int(value: Any, default: int) -> int:
    try:
        return max(2, int(value))
    except (TypeError, ValueError):
        return default


# Headings that open a part about the company, its team or the hiring process,
# or a list of pluses. What follows them, up to the next heading about the role,
# is not asked of the candidate: "Core Tech Stack: React, .NET" describes the team.
_SKIP_HEADINGS = re.compile(
    r"^\W*(?:about the company|about us|sobre a empresa|sobre nos|quem somos|nossa empresa|"
    r"(?:project'?s )?core tech stack|engineering team|nosso time|nossa stack|stack da empresa|"
    r"benefits|beneficios|o que oferecemos|we offer|interview process|processo seletivo|etapas do processo|"
    r"highlights|key details|bonus skills|nice to have|diferenciais|desejaveis?|seria um diferencial)\b[^.;]{0,60}$"
)
_ROLE_HEADINGS = re.compile(
    r"^\W*(?:requirements|requisitos|qualifica|responsibilities|responsabilidades|atribuic|atividades|"
    r"about the role|sobre a vaga|o que voce vai fazer|what you will do|what you'll do|descricao da vaga)\b[^.;]{0,60}$"
)


def required_text(job: dict[str, Any]) -> str:
    """Title plus what the posting requires, folded for matching."""
    required, _optional = split_requirements(str(job.get("description") or ""))
    kept: list[str] = []
    skipping = False
    for line in required.split("\n"):
        folded = _fold(line)
        if _SKIP_HEADINGS.match(folded):
            skipping = True
            continue
        if _ROLE_HEADINGS.match(folded):
            skipping = False
        if not skipping:
            kept.append(folded)
    return _fold(job.get("title") or "") + "\n" + "\n".join(kept)


def detect_fronts(job: dict[str, Any], config: dict[str, Any]) -> list[dict[str, Any]]:
    """Return the fronts found in the title and required items, in pack order."""
    fronts = _settings(config).get("fronts") or []
    text = required_text(job)
    for namesake in sorted((str(t) for t in _settings(config).get("not_fronts") or []), key=len, reverse=True):
        text = _pattern(namesake).sub(" | ", text)
    found: list[dict[str, Any]] = []
    for front in fronts:
        if not isinstance(front, dict) or not front.get("key"):
            continue
        hidden = text
        for namesake in sorted((str(t) for t in front.get("not_signals") or []), key=len, reverse=True):
            hidden = _pattern(namesake).sub(" | ", hidden)
        hits = [str(sig) for sig in front.get("signals") or [] if _pattern(str(sig)).search(hidden)]
        if hits:
            found.append({
                "key": str(front["key"]),
                "label": str(front.get("label") or front["key"]),
                "area": str(front.get("area") or front["key"]),
                "matches": hits[:3],
            })
    return found


def thresholds(config: dict[str, Any], seniority_level: str) -> tuple[int, int]:
    """Return ``(wide_at, alert_at)`` for this posting's level.

    ``wide_at`` counts fronts. ``alert_at`` is a weighted score, except for junior and
    internship postings, where it counts fronts (``junior_at``): at that level any
    three fronts are already a scope beyond "a defined scope, with guidance".
    """
    settings = _settings(config)
    wide_at = _int(settings.get("wide_at"), DEFAULT_WIDE_AT)
    alert_at = _int(settings.get("alert_at"), DEFAULT_ALERT_AT)
    if seniority_level in EARLY_LEVELS:
        alert_at = _int(settings.get("junior_at"), DEFAULT_JUNIOR_AT)
        wide_at = min(wide_at, alert_at)
    elif seniority_level in LEADERSHIP_LEVELS:
        alert_at += 1
        wide_at += 1
    return wide_at, alert_at


def home_area(config: dict[str, Any], fronts: list[dict[str, Any]], track: str = "") -> str:
    """The posting's own area: from its track when the pack maps it, else its most frequent area."""
    mapped = (_settings(config).get("track_areas") or {}).get(track)
    if mapped:
        return str(mapped)
    areas = [f["area"] for f in fronts]
    return max(areas, key=areas.count) if areas else ""


def weighted_score(config: dict[str, Any], fronts: list[dict[str, Any]], home: str) -> int:
    """Fronts of the home area count 1; fronts of other areas count ``other_weight``."""
    try:
        weight = max(1, int(_settings(config).get("other_weight", DEFAULT_OTHER_WEIGHT)))
    except (TypeError, ValueError):
        weight = DEFAULT_OTHER_WEIGHT
    return sum(1 if f["area"] == home else weight for f in fronts)


def declares_generalist(job: dict[str, Any], config: dict[str, Any]) -> bool:
    """True when the posting says openly that one person covers the whole field."""
    text = _fold(f"{job.get('title') or ''}\n{job.get('description') or ''}")
    return any(_pattern(str(sig)).search(text) for sig in _settings(config).get("generalist_signals") or [])


def evaluate(job: dict[str, Any], config: dict[str, Any], seniority_level: str, track: str = "") -> dict[str, Any]:
    """Return the fronts found and the badge or alert they lead to, if any."""
    settings = _settings(config)
    if not settings.get("fronts"):
        return {"fronts": [], "alert": None, "badge": None, "generalist": False, "score": 0}
    fronts = detect_fronts(job, config)
    wide_at, alert_at = thresholds(config, seniority_level)
    generalist = seniority_level not in EARLY_LEVELS and declares_generalist(job, config)
    if generalist:
        # An honest "first security hire" posting: broad by design, so only the neutral badge.
        alert_at = 99
    labels = [f["label"] for f in fronts]
    count = len(fronts)
    score = count if seniority_level in EARLY_LEVELS else weighted_score(config, fronts, home_area(config, fronts, track))
    alert = badge = None
    if score >= alert_at:
        alert = {
            "key": "mixed_fronts",
            "label": str(settings.get("alert_label") or "Várias especialidades numa vaga só"),
            "detail": str(
                settings.get("alert_detail")
                or "Os requisitos obrigatórios cobrem {n} frentes que costumam ser de pessoas ou times diferentes."
            ).replace("{n}", str(count)),
            "matches": labels,
        }
    elif count >= wide_at:
        badge = {
            "key": "wide_posting",
            "label": str(settings.get("wide_label") or "Vaga ampla"),
            "detail": str(
                settings.get("wide_detail")
                or "Os requisitos cobrem {n} frentes. Pode ser normal na área; confira o que é dia a dia e o que é eventual."
            ).replace("{n}", str(count)),
            "matches": labels,
        }
    return {"fronts": fronts, "alert": alert, "badge": badge, "generalist": generalist, "score": score}
