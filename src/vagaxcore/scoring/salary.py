"""Read the pay a posting states, so the card can show it next to what it asks.

Only amounts next to pay words count ("salário", "remuneração", "bolsa", "faixa"),
and amounts next to benefit words ("vale", "auxílio", "bônus", "benefício") never do.
No market table and no PJ-to-CLT conversion: a stale table or a tax guess would
mislead more than it helps. The card shows the amount and the regime as written.
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any

_AMOUNT = r"(\d{1,3}(?:[.,\s]\d{3})+|\d+)(?:,(\d{2}))?\s*(mil|k)?"
_CURRENCY = r"(r\$|us\$|usd|eur|€|\$)"
_MONEY = re.compile(
    rf"{_CURRENCY}\s*{_AMOUNT}(?:\s*(?:a|ate|-|–|e|to)\s*(?:{_CURRENCY}\s*)?{_AMOUNT})?"
)
_CEILING = re.compile(r"\b(?:ate|up to|no maximo|maximo de)\W*$")
_SYMBOLS = {"r$": "R$", "us$": "US$", "usd": "US$", "$": "US$", "eur": "€", "€": "€"}
_PAY_WORDS = re.compile(
    r"\b(?:salario|salarial|remuneracao|bolsa|faixa|pagamento|ganho|pretensao|valor (?:mensal|hora)|salary|compensation|pay)"
)
_BENEFIT_WORDS = re.compile(
    r"\b(?:vale|va|vr|vt|auxilio|bonus|beneficio|plr|ppr|reembolso|desconto|subsidio|premio|comissao|gympass|wellhub)\b"
)
_STIPEND = re.compile(r"\bbolsa[\s-]auxilio\b")
_HOUR = re.compile(r"^\s*(?:/|por|p/|per)?\s*(?:hora|h|hour|hr)\b")
_YEAR = re.compile(r"^\s*(?:/|por|p/|per)?\s*(?:ano|anual|year|yr|annual)\b")
_MONTH = re.compile(r"^\s*(?:/|por|p/|per)?\s*(?:mes|mensal|month|mo)\b")
_REGIMES = (
    (re.compile(r"\bclt\b"), "CLT"),
    (re.compile(r"\b(?:pj|pessoa juridica)\b"), "PJ"),
    (re.compile(r"\b(?:bolsa[\s-]auxilio|estagio)\b"), "Estágio"),
)
MIN_MONTHLY = 300  # Smaller amounts next to pay words are usually daily meal or transport values.
MAX_AMOUNT = 10_000_000  # No real pay is higher; postings are untrusted, and a huge number would overflow.


def _fold(text: str) -> str:
    plain = unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode().casefold()
    return " ".join(re.sub(r"<[^<>]+>", " ", plain).split())


def _value(number: str | None, cents: str | None, unit: str | None) -> float | None:
    if not number:
        return None
    value = float(re.sub(r"[.,\s]", "", number)) + (int(cents) / 100 if cents else 0)
    value = value * 1000 if unit else value
    return value if value <= MAX_AMOUNT else None


def _format(value: float, symbol: str = "R$") -> str:
    whole = f"{round(value):,}".replace(",", ".")
    return f"{symbol} {whole}"


def parse_salary(text: str) -> dict[str, Any] | None:
    """Return the first stated pay in ``text`` with its period, or ``None``."""
    folded = _fold(text)
    for match in _MONEY.finditer(folded):
        before = folded[max(0, match.start() - 45) : match.start()]
        after = folded[match.end() : match.end() + 25]
        stipend = bool(_STIPEND.search(before))
        if not stipend and _BENEFIT_WORDS.search(_STIPEND.sub(" ", before[-25:])):
            continue
        if not (stipend or _PAY_WORDS.search(before) or re.match(r"^\s*(?:/|por)\s*(?:mes|hora|h|ano)\b", after)):
            continue
        symbol = _SYMBOLS.get(match.group(1), "R$")
        low = _value(match.group(2), match.group(3), match.group(4))
        high = _value(match.group(6), match.group(7), match.group(8)) if match.group(6) else low
        if low is None or high is None:
            continue
        if match.group(8) and not match.group(4):
            low *= 1000  # "R$ 4 a 6 mil"
            if low > MAX_AMOUNT:
                continue
        period = "hora" if _HOUR.search(after) else "ano" if _YEAR.search(after) else "mês" if _MONTH.search(after) else ""
        if period in ("", "mês") and high < MIN_MONTHLY:
            continue
        low, high = min(low, high), max(low, high)
        ceiling = low == high and bool(_CEILING.search(before))
        shown = _format(low, symbol) if low == high else f"{_format(low, symbol)} a {_format(high, symbol)}"
        if ceiling:
            shown = f"até {shown}"
        text = f"{shown}/{period}" if period else shown
        return {"low": low, "high": high, "period": period, "ceiling": ceiling, "currency": symbol, "text": text}
    return None


def detect_regime(text: str) -> str:
    """Return ``PJ``, ``CLT`` or ``Estágio`` when the posting names one, else ``""``."""
    folded = _fold(text)
    found = [label for pattern, label in _REGIMES if pattern.search(folded)]
    if "CLT" in found and "PJ" in found:
        return "CLT ou PJ"
    return found[0] if found else ""


def describe(job: dict[str, Any], contract_label: str = "") -> dict[str, Any]:
    """Return what the card shows about pay: an amount, or that none was stated."""
    stated = str(job.get("salary") or "")
    description = str(job.get("description") or "")
    found = parse_salary(stated if "$" in stated or "€" in stated else f"salário R$ {stated}") if stated else None
    found = found or parse_salary(description)
    regime = contract_label or detect_regime(f"{stated} {description}")
    if not found:
        return {"stated": False, "text": "Salário não informado", "regime": regime}
    # The card already shows a known contract on its own badge.
    text = found["text"] + (f" · {regime}" if regime and not contract_label else "")
    return {**found, "stated": True, "text": text, "regime": regime}
