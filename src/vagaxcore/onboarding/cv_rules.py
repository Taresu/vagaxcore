"""Resume rule catalog shared by the guide page and the local resume check."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

_CATALOG_PATH = Path(__file__).with_name("cv_rules.yml")
_STATES = frozenset({"fix", "review", "self_check"})
_SECTIONS = frozenset({"include", "remove", "results", "before_sending"})
_EVIDENCE = frozenset({"study", "official", "recommendation", "ours"})


@dataclass(frozen=True)
class CvSource:
    name: str
    url: str
    read_on: str


@dataclass(frozen=True)
class CvRule:
    id: str
    state: str
    section: str
    title: str
    reason: str
    action: str
    evidence: str
    automated: bool
    source: CvSource | None


def _text(raw: dict[str, Any], field: str, where: str) -> str:
    value = raw.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where}: '{field}' must be a non-empty text")
    return value.strip()


def _choice(raw: dict[str, Any], field: str, allowed: frozenset[str], where: str) -> str:
    value = raw.get(field)
    if value not in allowed:
        raise ValueError(f"{where}: '{field}' must be one of {sorted(allowed)}")
    return str(value)


def _source(raw: dict[str, Any], evidence: str, where: str) -> CvSource | None:
    value = raw.get("source")
    if (value is None) != (evidence == "ours"):
        raise ValueError(f"{where}: 'source' is required unless evidence is 'ours'")
    if value is None:
        return None
    if not isinstance(value, dict):
        raise ValueError(f"{where}: 'source' must be a mapping")
    source = CvSource(*(_text(value, field, f"{where} source") for field in ("name", "url", "read_on")))
    if not source.url.startswith("https://"):
        raise ValueError(f"{where}: 'source' url must use https")
    date.fromisoformat(source.read_on)
    return source


def parse_cv_rules(raw: list[dict[str, Any]]) -> tuple[CvRule, ...]:
    """Validate raw catalog entries; a bad one raises ``ValueError`` naming the field."""
    rules: list[CvRule] = []
    seen: set[str] = set()
    for item in raw:
        rule_id = _text(item, "id", "rule")
        if rule_id in seen:
            raise ValueError(f"rule {rule_id}: repeated 'id'")
        seen.add(rule_id)
        where = f"rule {rule_id}"
        state = _choice(item, "state", _STATES, where)
        section = _choice(item, "section", _SECTIONS, where)
        evidence = _choice(item, "evidence", _EVIDENCE, where)
        automated = item.get("automated")
        if not isinstance(automated, bool):
            raise ValueError(f"{where}: 'automated' must be true or false")
        rules.append(CvRule(
            id=rule_id,
            state=state,
            section=section,
            title=_text(item, "title", where),
            reason=_text(item, "reason", where),
            action=_text(item, "action", where),
            evidence=evidence,
            automated=automated,
            source=_source(item, evidence, where),
        ))
    return tuple(rules)


@lru_cache(maxsize=1)
def load_cv_rules() -> tuple[CvRule, ...]:
    """Return the packaged catalog, in display order."""
    return parse_cv_rules(yaml.safe_load(_CATALOG_PATH.read_text(encoding="utf-8")))


def rule_by_id(rule_id: str) -> CvRule:
    for rule in load_cv_rules():
        if rule.id == rule_id:
            return rule
    raise KeyError(rule_id)
