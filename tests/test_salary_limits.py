"""Absurd amounts in a posting must not stop the collection."""
from __future__ import annotations

import pytest

from vagaxcore.scoring import salary

HUGE = "9" * 400


@pytest.mark.parametrize(
    "text",
    [
        f"Salário: R$ {HUGE}",
        f"Salário: R$ {HUGE} mil",
        "Salário: R$ " + ".".join(["999"] * 150),
        f"Salário de R$ 5.000 a R$ {HUGE}",
        "Salário: R$ 999.999.999.999",
    ],
)
def test_an_absurd_amount_is_ignored(text: str) -> None:
    assert salary.parse_salary(text) is None
    assert salary.describe({"description": text})["text"] == "Salário não informado"
    assert salary.describe({"salary": text})["stated"] is False


def test_a_real_amount_after_an_absurd_one_is_still_read() -> None:
    found = salary.parse_salary(f"Salário: R$ {HUGE}. Salário: R$ 5.000 a R$ 7.500 por mês")
    assert found is not None
    assert found["text"] == "R$ 5.000 a R$ 7.500/mês"


def test_high_but_real_yearly_pay_is_kept() -> None:
    found = salary.parse_salary("Salary: US$ 250,000 per year")
    assert found is not None
    assert (found["high"], found["period"]) == (250000, "ano")
