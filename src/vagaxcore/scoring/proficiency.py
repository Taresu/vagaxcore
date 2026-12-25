"""Deterministic English and Excel proficiency detection, normalization, and card alerts.

Proficiency levels are surfaced as transparent badges and optional quick-filter flags
without altering the 45/20/20/15 Fit score breakdown.
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any

ENGLISH_OPTIONS: tuple[dict[str, str], ...] = (
    {"key": "", "label": "Não informar"},
    {"key": "basic", "label": "Básico / Leitura técnica"},
    {"key": "intermediate", "label": "Intermediário"},
    {"key": "advanced", "label": "Avançado"},
    {"key": "fluent", "label": "Fluente"},
)

EXCEL_OPTIONS: tuple[dict[str, str], ...] = (
    {"key": "", "label": "Não informar"},
    {"key": "basic", "label": "Básico"},
    {"key": "intermediate", "label": "Intermediário"},
    {"key": "advanced", "label": "Avançado (VBA / Power Query)"},
)

ENGLISH_RANK: dict[str, int] = {"": 0, "basic": 1, "intermediate": 2, "advanced": 3, "fluent": 4}
EXCEL_RANK: dict[str, int] = {"": 0, "basic": 1, "intermediate": 2, "advanced": 3}

ENGLISH_SHORT: dict[str, str] = {
    "basic": "básico/técnico",
    "intermediate": "intermediário",
    "advanced": "avançado",
    "fluent": "fluente",
}
EXCEL_SHORT: dict[str, str] = {
    "basic": "básico",
    "intermediate": "intermediário",
    "advanced": "avançado",
}

TRANSVERSAL_SKILL_CHIPS: tuple[str, ...] = (
    "Pacote Office",
    "Word",
    "PowerPoint",
    "Google Workspace",
    "Google Sheets",
    "Metodologias Ágeis",
    "Scrum",
    "Kanban",
    "Git",
    "Notion",
    "Jira",
)

_ENGLISH_ALIASES: dict[str, str] = {
    "": "",
    "nenhum": "",
    "none": "",
    "nao informar": "",
    "basic": "basic",
    "basico": "basic",
    "tecnico": "basic",
    "instrumental": "basic",
    "leitura": "basic",
    "leitura tecnica": "basic",
    "basico / leitura tecnica": "basic",
    "intermediate": "intermediate",
    "intermediario": "intermediate",
    "advanced": "advanced",
    "avancado": "advanced",
    "fluent": "fluent",
    "fluente": "fluent",
    "native": "fluent",
    "nativo": "fluent",
}

_EXCEL_ALIASES: dict[str, str] = {
    "": "",
    "nenhum": "",
    "none": "",
    "nao informar": "",
    "basic": "basic",
    "basico": "basic",
    "intermediate": "intermediate",
    "intermediario": "intermediate",
    "advanced": "advanced",
    "avancado": "advanced",
}

_ENGLISH_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "fluent",
        re.compile(
            r"\b(?:"
            r"ingles fluente|ingles nativo|ingles avancado/fluente|ingles avancado ou fluente|"
            r"ingles para conversacao|conversacao em ingles|fluencia em ingles|"
            r"fluent english|english fluent|ingles c1|ingles c2|"
            r"nivel c1\b.{0,20}\bingles|nivel c2\b.{0,20}\bingles"
            r")\b"
        ),
    ),
    (
        "advanced",
        re.compile(
            r"\b(?:"
            r"ingles avancado|advanced english|english advanced|"
            r"ingles intermediario/avancado|ingles intermediario a avancado|"
            r"ingles intermediario ou avancado|ingles b2/c1"
            r")\b"
        ),
    ),
    (
        "intermediate",
        re.compile(
            r"\b(?:"
            r"ingles intermediario|intermediate english|english intermediate|"
            r"ingles b1|ingles b2"
            r")\b"
        ),
    ),
    (
        "basic",
        re.compile(
            r"\b(?:"
            r"ingles basico|ingles tecnico|ingles instrumental|ingles para leitura|"
            r"leitura tecnica em ingles|leitura em ingles|"
            r"basic english|technical english|ingles a1|ingles a2"
            r")\b"
        ),
    ),
)

_EXCEL_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "advanced",
        re.compile(
            r"\b(?:"
            r"excel avancado|excel intermediario/avancado|excel intermediario a avancado|"
            r"excel intermediario ou avancado|advanced excel|excel com vba|"
            r"excel com macros?|excel com power query|excel/vba|excel e vba"
            r")\b"
        ),
    ),
    (
        "intermediate",
        re.compile(
            r"\b(?:"
            r"excel intermediario|intermediate excel|"
            r"excel basico/intermediario|excel basico a intermediario"
            r")\b"
        ),
    ),
    (
        "basic",
        re.compile(r"\b(?:excel basico|basic excel)\b"),
    ),
)

_WORD_CONTEXT_RE = re.compile(r"\b(?:office|excel|powerpoint|microsoft)\b")
_CV_TRANSVERSAL_PATTERNS: tuple[tuple[str, re.Pattern[str], bool], ...] = (
    ("Pacote Office", re.compile(r"\b(?:pacote office|microsoft office)\b"), False),
    ("Excel", re.compile(r"\b(?:excel|microsoft excel)\b"), False),
    ("Word", re.compile(r"\b(?:microsoft word|word)\b"), True),
    ("PowerPoint", re.compile(r"\bpower\s?point\b"), False),
    ("Google Workspace", re.compile(r"\b(?:google workspace|g suite)\b"), False),
    ("Google Sheets", re.compile(r"\b(?:google sheets|planilhas google)\b"), False),
)


def _fold(value: object) -> str:
    text = unicodedata.normalize("NFKD", str(value or "")).encode("ascii", "ignore").decode("ascii")
    return " ".join(text.lower().split())


def normalize_english_level(raw: object, *, strict: bool = False) -> str:
    """Normalize an English proficiency value to ``"" | basic | intermediate | advanced | fluent``."""
    folded = _fold(raw)
    if folded in _ENGLISH_ALIASES:
        return _ENGLISH_ALIASES[folded]
    if strict:
        raise ValueError(f"Unsupported English level: {raw!r}")
    return ""


def normalize_excel_level(raw: object, *, strict: bool = False) -> str:
    """Normalize an Excel proficiency value to ``"" | basic | intermediate | advanced``."""
    folded = _fold(raw)
    if folded in _EXCEL_ALIASES:
        return _EXCEL_ALIASES[folded]
    if strict:
        raise ValueError(f"Unsupported Excel level: {raw!r}")
    return ""


def detect_english_requirement(text: str) -> str:
    """Return the highest English proficiency level mentioned in ``text``, or ``""``."""
    folded = _fold(text)
    if not folded:
        return ""
    for level, pattern in _ENGLISH_PATTERNS:
        if pattern.search(folded):
            return level
    return ""


def detect_excel_requirement(text: str) -> str:
    """Return the highest Excel proficiency level mentioned in ``text``, or ``""``."""
    folded = _fold(text)
    if not folded:
        return ""
    for level, pattern in _EXCEL_PATTERNS:
        if pattern.search(folded):
            return level
    return ""


def detect_cv_transversal_skills(cv_text: str) -> list[str]:
    """Extract canonical Office/Google Workspace skills mentioned in a resume."""
    folded = _fold(cv_text)
    if not folded:
        return []
    has_word_ctx = bool(_WORD_CONTEXT_RE.search(folded))
    found: list[str] = []
    for label, pattern, needs_word_context in _CV_TRANSVERSAL_PATTERNS:
        if needs_word_context and "microsoft word" not in folded and not has_word_ctx:
            continue
        if pattern.search(folded):
            found.append(label)
    return found


def evaluate_proficiencies(job: dict[str, Any], config: dict[str, Any]) -> dict[str, Any]:
    """Compare job English/Excel requirements against candidate profile levels."""
    text = f"{job.get('title', '')} {job.get('description', '')}"
    req_en = detect_english_requirement(text)
    req_ex = detect_excel_requirement(text)
    profile = config.get("profile") or {}
    cand_en = normalize_english_level(profile.get("english_level"))
    cand_ex = normalize_excel_level(profile.get("excel_level"))

    english_gap = bool(req_en and cand_en and ENGLISH_RANK[cand_en] < ENGLISH_RANK[req_en])
    excel_gap = bool(req_ex and cand_ex and EXCEL_RANK[cand_ex] < EXCEL_RANK[req_ex])

    info_badges: list[dict[str, Any]] = []
    alerts: list[dict[str, Any]] = []

    if req_en:
        if english_gap:
            alerts.append({
                "key": "english_gap",
                "label": f"Pede inglês {ENGLISH_SHORT[req_en]}",
                "detail": (
                    f"A vaga menciona inglês {ENGLISH_SHORT[req_en]} "
                    f"e seu perfil indica {ENGLISH_SHORT[cand_en]}."
                ),
                "matches": [f"inglês {ENGLISH_SHORT[req_en]}"],
            })
        else:
            detail = (
                f"A vaga menciona inglês {ENGLISH_SHORT[req_en]} "
                f"(seu perfil indica {ENGLISH_SHORT[cand_en]})."
                if cand_en
                else f"A vaga menciona inglês {ENGLISH_SHORT[req_en]}."
            )
            info_badges.append({
                "key": "english_requirement",
                "label": f"Inglês: {ENGLISH_SHORT[req_en]}" + (" ✓" if cand_en else ""),
                "detail": detail,
                "matches": [f"inglês {ENGLISH_SHORT[req_en]}"],
            })

    if req_ex:
        if excel_gap:
            alerts.append({
                "key": "excel_gap",
                "label": f"Pede Excel {EXCEL_SHORT[req_ex]}",
                "detail": (
                    f"A vaga menciona Excel {EXCEL_SHORT[req_ex]} "
                    f"e seu perfil indica {EXCEL_SHORT[cand_ex]}."
                ),
                "matches": [f"excel {EXCEL_SHORT[req_ex]}"],
            })
        else:
            detail = (
                f"A vaga menciona Excel {EXCEL_SHORT[req_ex]} "
                f"(seu perfil indica {EXCEL_SHORT[cand_ex]})."
                if cand_ex
                else f"A vaga menciona Excel {EXCEL_SHORT[req_ex]}."
            )
            info_badges.append({
                "key": "excel_requirement",
                "label": f"Excel: {EXCEL_SHORT[req_ex]}" + (" ✓" if cand_ex else ""),
                "detail": detail,
                "matches": [f"excel {EXCEL_SHORT[req_ex]}"],
            })

    return {
        "required_english": req_en,
        "required_excel": req_ex,
        "english_gap": english_gap,
        "excel_gap": excel_gap,
        "info_badges": info_badges,
        "alerts": alerts,
    }
