"""Job-posting alerts, area by area: what must warn, what must stay neutral, what must stay quiet.

The battery lives in ``tests/fixtures/job_alert_battery.yml``. Besides checking each
case, it measures how the fronts threshold behaves, so a change to the pack that
starts warning on honest postings, or stops warning on inflated ones, fails here.
"""
from __future__ import annotations

from copy import deepcopy
from functools import cache
from pathlib import Path
from typing import Any

import pytest
import yaml

from vagaxcore import pipeline
from vagaxcore.core.config import load_config

REPO_ROOT = Path(__file__).resolve().parents[1]
BATTERY = yaml.safe_load((REPO_ROOT / "tests" / "fixtures" / "job_alert_battery.yml").read_text(encoding="utf-8"))
CASES = [
    (area, group["profile"], case)
    for area, group in BATTERY.items()
    for case in group["cases"]
]


@cache
def _config(profile: str) -> dict[str, Any]:
    return load_config(REPO_ROOT / "examples" / profile, packs_dir=REPO_ROOT / "packs")


def _score(profile: str, case: dict[str, Any], config: dict[str, Any] | None = None) -> dict[str, Any]:
    job = {
        "id": case["id"],
        "source": "Gupy",
        "title": case["title"],
        "company": "Empresa Exemplo",
        "location": "Remoto",
        "modality": "remoto",
        "description": case["description"],
        "url": "https://example.com/vaga",
    }
    cfg = config or deepcopy(_config(profile))
    scored = pipeline.score_all([job], cfg, protected_ids={case["id"]})
    assert len(scored) == 1
    return scored[0]


def _outcome(item: dict[str, Any]) -> str:
    if any(a["key"] == "mixed_fronts" for a in item["scope_alerts"]):
        return "alert"
    if any(b["key"] == "wide_posting" for b in item["info_badges"]):
        return "wide"
    return "none"


@pytest.mark.parametrize(("area", "profile", "case"), CASES, ids=[f"{a}-{c['id']}" for a, _p, c in CASES])
def test_battery_case(area: str, profile: str, case: dict[str, Any]) -> None:
    item = _score(profile, case)
    assert _outcome(item) == case["expect"], (area, case["id"], item["role_fronts"])
    if "level" in case:
        assert item["seniority_level"] == case["level"], (case["id"], item["seniority_evidence"])
    if "internship_alert" in case:
        has_alert = any(a["key"] == "inflated_internship" for a in item["scope_alerts"])
        assert has_alert is case["internship_alert"], (case["id"], item["seniority_evidence"])
    for key in case.get("fronts_absent") or []:
        front_keys = {f["key"] for f in pipeline.role_fronts.detect_fronts({"title": case["title"], "description": case["description"]}, _config(profile))}
        assert key not in front_keys, (case["id"], front_keys)
    if "pay" in case:
        assert item["pay_text"] == case["pay"]
    if "badge" in case:
        assert case["badge"] in {b["key"] for b in item["info_badges"]}
    for key in case.get("badge_absent") or []:
        assert key not in {b["key"] for b in item["info_badges"]}, (case["id"], item["info_badges"])
    alert_keys = {a["key"] for a in item["scope_alerts"]}
    for key in case.get("scope") or []:
        assert key in alert_keys, (case["id"], alert_keys)
    for key in case.get("scope_absent") or []:
        assert key not in alert_keys, (case["id"], alert_keys)


def test_the_fit_never_changes_because_of_the_fronts_count() -> None:
    """A mid-level posting is warned about, never scored down, for its breadth."""
    case = next(c for _a, _p, c in CASES if c["id"] == "post_pentester_pleno")
    with_fronts = _score("tech-seguranca", case)
    without = deepcopy(_config("tech-seguranca"))
    without["role_fronts"] = {}
    assert _score("tech-seguranca", case, without)["score"] == with_fronts["score"]


def test_the_fit_never_changes_because_of_the_fronts_count_in_any_battery_case() -> None:
    """Juniors included: three fronts change the level label and warn, but cost no points."""
    changed = {}
    for _area, profile, case in CASES:
        without = deepcopy(_config(profile))
        without["role_fronts"] = {}
        scores = (_score(profile, case)["score"], _score(profile, case, without)["score"])
        if scores[0] != scores[1]:
            changed[case["id"]] = scores
    assert changed == {}


def test_a_junior_with_many_fronts_keeps_its_label_and_years_still_cost_points() -> None:
    base = {"id": "j", "title": "Desenvolvedor Júnior"}
    many = next(c for _a, _p, c in CASES if c["id"] == "junior_four_fronts")
    assert _score("tech-junior", many)["seniority_level"] == "misleading_junior"
    plain = _score("tech-junior", {**base, "description": "Requisitos: JavaScript."})
    years = _score("tech-junior", {**base, "description": "Requisitos: JavaScript e 3 anos de experiência."})
    assert years["seniority_level"] == "misleading_junior"
    assert years["seniority"] < plain["seniority"]


@pytest.mark.parametrize(
    ("title", "selected", "expected"),
    [
        ("Designer Gráfico Pleno", ["graphic_visual"], True),
        # A second choice does not silence the warnings of the first one.
        ("Designer Gráfico Pleno", ["graphic_visual", "social_content"], True),
        # Who looks only for social media work is not drifting into it.
        ("Designer Gráfico Pleno", ["social_content"], False),
        # The posting is openly the other job the person chose.
        ("Analista de Social Media", ["graphic_visual", "social_content"], False),
        ("Designer Gráfico e Social Media", ["graphic_visual", "social_content"], False),
    ],
)
def test_scope_alerts_follow_the_posting_track_when_the_person_chose_several(
    title: str, selected: list[str], expected: bool
) -> None:
    cfg = deepcopy(_config("design-ux-ui"))
    cfg["profile"] = {**(cfg.get("profile") or {}), "selected_tracks": selected}
    case = {
        "id": "t",
        "title": title,
        "description": "Requisitos:\n- Gerenciar as redes sociais e o calendário editorial\n- Gestão de tráfego pago\n- Copywriting",
    }
    item = _score("design-ux-ui", case, cfg)
    keys = {a["key"] for a in item["scope_alerts"]}
    assert ({"social_media_metrics", "copy_and_script"} <= keys) is expected, keys
    if expected:
        # The alert says it does not lower the Fit, so its terms cannot be gaps.
        assert not {"copywriting"} & {str(g).casefold() for g in item["gaps"]}


def _confusion(alert_at: int) -> tuple[int, int]:
    """False warnings and missed warnings across the battery for one ``alert_at``."""
    false_alerts = missed = 0
    for _area, profile, case in CASES:
        cfg = deepcopy(_config(profile))
        cfg["role_fronts"] = {**cfg["role_fronts"], "alert_at": alert_at}
        got = _outcome(_score(profile, case, cfg)) == "alert"
        wanted = case["expect"] == "alert"
        false_alerts += got and not wanted
        missed += wanted and not got
    return false_alerts, missed


def test_the_pack_threshold_is_the_one_with_no_false_or_missed_warnings() -> None:
    """Below the pack's weighted score honest broad postings warn; above it inflated ones slip by."""
    table = {alert_at: _confusion(alert_at) for alert_at in (4, 5, 6, 7, 8)}
    assert table[6] == (0, 0), table
    assert table[4][0] > 0, table
    assert table[8][1] > 0, table


def test_every_area_of_both_packs_has_cases_that_warn_and_cases_that_do_not() -> None:
    for area, group in BATTERY.items():
        expects = {case["expect"] for case in group["cases"]}
        if area in ("infrastructure", "data", "qa", "development", "security", "design", "internship"):
            assert "alert" in expects and "none" in expects, area


def test_strict_mode_reads_the_level_from_the_title_and_keeps_inflated_juniors_visible() -> None:
    cfg = deepcopy(_config("tech-junior"))
    cfg["search"] = {**cfg.get("search", {}), "strict_preferences": True, "max_days": 0}
    jobs = [
        {"id": "learns_from_seniors", "title": "Desenvolvedor Júnior", "source": "Gupy",
         "description": "Você vai aprender com pessoas sênior do time. Requisitos: JavaScript."},
        {"id": "asks_two_years", "title": "Desenvolvedor Júnior", "source": "Gupy",
         "description": "Requisitos: experiência mínima de 2 anos com JavaScript."},
    ]
    kept = {job["id"] for job in pipeline.filter_jobs(jobs, cfg)}
    assert kept == {"learns_from_seniors", "asks_two_years"}
