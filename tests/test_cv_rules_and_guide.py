"""Tests for the resume rule catalog, the three audit states, and the guide page."""
from __future__ import annotations

from datetime import date

import pytest

from vagaxcore.onboarding.cv_rules import load_cv_rules, parse_cv_rules, rule_by_id


def test_catalog_is_complete_and_unique() -> None:
    rules = load_cv_rules()
    assert len({r.id for r in rules}) == len(rules) == 13
    for rule in rules:
        assert rule.state in {"fix", "review", "self_check"}
        assert rule.section in {"include", "remove", "results", "before_sending"}
        assert rule.title and rule.reason and rule.action
        assert (rule.source is None) == (rule.evidence == "ours")
        if rule.source:
            assert rule.source.url.startswith("https://") and rule.source.name
            date.fromisoformat(rule.source.read_on)


def test_catalog_copy_makes_no_promise() -> None:
    text = " ".join(f"{r.title} {r.reason} {r.action}" for r in load_cv_rules()).lower()
    for banned in ("pronto para envio", "garant", "7 segundos", "dado sensível", "dados sensíveis"):
        assert banned not in text


def test_rule_by_id() -> None:
    assert rule_by_id("contact_email").state == "fix"
    with pytest.raises(KeyError):
        rule_by_id("missing")


_VALID = {
    "id": "x", "state": "review", "section": "include", "automated": False, "title": "T",
    "reason": "R", "action": "A", "evidence": "ours", "source": None,
}


@pytest.mark.parametrize(
    ("change", "field"),
    [
        ({"state": "blocker"}, "state"),
        ({"section": "other"}, "section"),
        ({"title": " "}, "title"),
        ({"automated": "yes"}, "automated"),
        ({"evidence": "official"}, "source"),
        ({"evidence": "official", "source": {"name": "N", "url": "http://x", "read_on": "2026-12-30"}}, "source"),
    ],
)
def test_invalid_rule_is_rejected(change: dict, field: str) -> None:
    assert len(parse_cv_rules([_VALID])) == 1
    with pytest.raises(ValueError, match=field):
        parse_cv_rules([{**_VALID, **change}])


def test_repeated_id_is_rejected() -> None:
    with pytest.raises(ValueError, match="id"):
        parse_cv_rules([_VALID, _VALID])
