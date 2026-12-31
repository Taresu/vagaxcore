"""Reading of fictional resumes from every area. A wrong owner is an error; an empty one is only a loss."""
from __future__ import annotations

from collections import Counter
from datetime import date
from pathlib import Path

import pytest
from cv_fictional import Sample, samples

from vagaxcore.core.config import load_pack
from vagaxcore.onboarding.parsed_cv import months_in, read_cv, skill_mentions

TODAY = date(2026, 6, 15)
SAMPLES = list(samples())
# The second job has no dates, so its skills stay without an owner.
EXPECTED_LOSS = {"emprego sem data"}


def _count(sample: Sample, path: Path) -> Counter[str]:
    path.write_bytes(sample.content)
    parsed = read_cv(path, today=TODAY)
    mentions = skill_mentions(parsed, load_pack(sample.pack))
    result: Counter[str] = Counter()
    for skill, job in sample.by_job.items():
        owners = {m.entry for m in mentions if m.skill.lower() == skill.lower() and m.entry and m.entry.section == "experience"}
        if not any(m.skill.lower() == skill.lower() for m in mentions):
            result["not in the pack"] += 1
            continue
        right = {entry for entry in owners if ("Júnior" in entry.title) == (job == 1)}
        result["wrong job"] += bool(owners - right)
        result["no job"] += not owners
        result["right job"] += bool(right) and owners == right
    result["proved by no job"] = sum(
        m.section == "experience" for m in mentions if m.skill.lower() in {name.lower() for name in sample.elsewhere}
    )
    result["wrong months"] = months_in(parsed.entries, TODAY) != sample.months
    return result


@pytest.mark.parametrize("layout", sorted({sample.layout for sample in SAMPLES}))
def test_no_skill_or_month_goes_to_the_wrong_job(layout: str, tmp_path: Path) -> None:
    total: Counter[str] = Counter()
    for sample in SAMPLES:
        if sample.layout == layout:
            total += _count(sample, tmp_path / f"cv.{sample.kind}")
    assert total["right job"] > 0
    assert (total["wrong job"], total["proved by no job"], total["wrong months"]) == (0, 0, 0), dict(total)
    assert bool(total["no job"]) == (layout in EXPECTED_LOSS), dict(total)
