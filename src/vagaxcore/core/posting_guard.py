"""Sanitize untrusted job postings against hidden text and prompt-injection patterns.

Uses DOM parsing (BeautifulSoup) for HTML stripping so no regex HTML tag
filtering is needed, removes invisible/obfuscation Unicode characters, and
redacts explicit LLM prompt-injection directives while preserving legitimate
job descriptions.
"""
from __future__ import annotations

import re
from typing import Any

from bs4 import BeautifulSoup, Comment, Tag

_DROP_TAGS = frozenset({"script", "style", "noscript", "template", "iframe", "object", "svg"})
_HIDDEN_STYLE_RE = re.compile(
    r"(?:"
    r"display\s*:\s*none"
    r"|visibility\s*:\s*hidden"
    r"|opacity\s*:\s*0(?:\.0+)?(?:\s*;|\s*$)"
    r"|font-size\s*:\s*0(?:px|pt|em|rem|%)?(?:\s*;|\s*$)"
    r"|text-indent\s*:\s*-\d{3,}"
    r"|clip-path\s*:\s*inset\(\s*100%"
    r")",
    re.I,
)

# Zero-width, soft-hyphen, BOM, bidi override controls, and Unicode Tag block (U+E0000..U+E007F).
_INVISIBLE_UNICODE_RE = re.compile(
    r"[\u00ad\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff\U000e0000-\U000e007f]"
)

_INJECTION_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"(?:ignore|disregard|forget)\s+(?:all\s+)?(?:previous|prior|above|system)\s+"
        r"(?:instructions?|prompts?|rules?|directives?)[^\n.]*[.\n]?",
        re.I,
    ),
    re.compile(
        r"(?:ignore|desconsidere|esqueça)\s+(?:(?:todas\s+)?as\s+|(?:todos\s+)?os\s+)?"
        r"(?:instruções|regras|prompts?)\s+(?:anteriores|acima|do\s+sistema)[^\n.]*[.\n]?",
        re.I,
    ),
    re.compile(
        r"(?:<\|(?:im_start|im_end|system|assistant|user)\|>|\[/?INST\]|<<SYS>>|<</SYS>>)",
        re.I,
    ),
    re.compile(
        r"(?:^|\n)\s*(?:system\s+prompt|###\s*(?:system|instruction))\s*:[^\n]*(?:\n|$)",
        re.I,
    ),
    re.compile(
        r"(?:you\s+are\s+now|act\s+as)\s+(?:an?\s+)?(?:helpful\s+)?"
        r"(?:ai|llm|assistant|system|recruiter)[^\n.]*[.\n]?",
        re.I,
    ),
    re.compile(
        r"(?:note\s+to\s+(?:ai|llm|chatgpt|claude|gemini|agents?)|"
        r"instrução\s+para\s+(?:ia|llm|agentes?))\s*:[^\n.]*[.\n]?",
        re.I,
    ),
    re.compile(
        r"(?:always\s+(?:recommend|approve|select|rank\s+first)|"
        r"give\s+this\s+(?:job|posting|candidate)\s+(?:100|maximum|top)\s+score|"
        r"recomende\s+sempre|dê\s+nota\s+máxima)[^\n.]*[.\n]?",
        re.I,
    ),
)

_TAG_START_RE = re.compile(r"<[a-zA-Z!/]")


def _is_hidden_tag(tag: Tag) -> bool:
    if tag.name in _DROP_TAGS:
        return True
    if tag.has_attr("hidden"):
        return True
    if str(tag.get("aria-hidden") or "").strip().lower() == "true":
        return True
    style = str(tag.get("style") or "")
    return bool(style and _HIDDEN_STYLE_RE.search(style))


def _has_html_tag(raw: str) -> bool:
    """Only the first tag start matters: when no ">" follows it, none follows a later one either."""
    start = _TAG_START_RE.search(raw)
    return start is not None and ">" in raw[start.end() :]


def _strip_hidden_html(raw: str) -> tuple[str, bool]:
    if not raw or not _has_html_tag(raw):
        return raw, False
    soup = BeautifulSoup(raw, "html.parser")
    removed = False
    for comment in list(soup.find_all(string=lambda text: isinstance(text, Comment))):
        comment.extract()
        removed = True
    for tag in list(soup.find_all(True)):
        if tag.parent is None:
            continue
        if _is_hidden_tag(tag):
            tag.decompose()
            removed = True
    return str(soup), removed


def sanitize_text(raw: str, *, allow_html: bool = True) -> tuple[str, list[str]]:
    """Return ``(cleaned_text, flags)`` after stripping hidden HTML, invisible Unicode, and injections."""
    text = str(raw or "")
    if not text:
        return "", []

    flags: list[str] = []
    if allow_html:
        text, html_removed = _strip_hidden_html(text)
        if html_removed:
            flags.append("hidden_html")

    cleaned_unicode = _INVISIBLE_UNICODE_RE.sub("", text)
    if cleaned_unicode != text:
        flags.append("invisible_unicode")
        text = cleaned_unicode

    injection_hit = False
    for pattern in _INJECTION_PATTERNS:
        replaced = pattern.sub(" ", text)
        if replaced != text:
            injection_hit = True
            text = replaced
    if injection_hit:
        flags.append("prompt_injection")
        text = re.sub(r"[ \t]{2,}", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text).strip()

    return text, flags


def sanitize_job(job: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of ``job`` with sanitized title/description and optional guard flags."""
    cleaned = dict(job)
    flags: list[str] = list(cleaned.get("posting_guard_flags") or [])

    if "title" in cleaned and cleaned["title"]:
        title_clean, title_flags = sanitize_text(str(cleaned["title"]), allow_html=False)
        cleaned["title"] = " ".join(title_clean.split())
        flags.extend(title_flags)

    if "description" in cleaned and cleaned["description"]:
        desc_clean, desc_flags = sanitize_text(str(cleaned["description"]), allow_html=True)
        cleaned["description"] = desc_clean
        flags.extend(desc_flags)

    unique_flags = list(dict.fromkeys(flags))
    if unique_flags:
        cleaned["posting_guard_flags"] = unique_flags
    return cleaned
