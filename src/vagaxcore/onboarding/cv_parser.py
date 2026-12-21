"""Deterministic CV text/PDF extraction and matching against a domain pack."""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path
from typing import Any

from pypdf import PdfReader
from pypdf.errors import FileNotDecryptedError, PdfReadError

from vagaxcore.core.query_catalog import SkillMatcher, resume_vocabulary


def _fold(text: str) -> str:
    folded = unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode("ascii")
    return " ".join(folded.lower().split())


def extract_cv_text(path: Path) -> str:
    """Extract plain text from a ``.txt``, ``.md``, or ``.pdf`` resume file."""
    target = Path(path)
    if not target.exists():
        raise FileNotFoundError(f"CV file not found: {target}")
    suffix = target.suffix.lower()
    if suffix == ".pdf":
        try:
            reader = PdfReader(str(target))
            pages = [page.extract_text() or "" for page in reader.pages]
        except FileNotDecryptedError as exc:
            raise ValueError("PDF protegido por senha. Exporte uma cópia sem senha para importar.") from exc
        except PdfReadError as exc:
            raise ValueError("PDF inválido ou corrompido. Exporte novamente o currículo.") from exc
        text = "\n".join(pages).strip()
    elif suffix in (".txt", ".md", ".markdown"):
        text = target.read_text(encoding="utf-8", errors="replace").strip()
    else:
        raise ValueError(f"Formato de currículo não suportado: {suffix!r}. Use .pdf, .txt ou .md.")
    if not text:
        raise ValueError(
            "Nenhum texto extraível no currículo. O VagaXcore não possui OCR; "
            "para PDF digitalizado ou imagem, aplique OCR localmente e revise o texto, "
            "ou forneça um PDF com texto, TXT ou Markdown não vazio."
        )
    return text


def _count_term(text_folded: str, term: str) -> int:
    needle = _fold(term)
    if not needle:
        return 0
    pattern = rf"(?<![a-z0-9]){re.escape(needle)}(?![a-z0-9])"
    return len(re.findall(pattern, text_folded))


def match_cv_against_pack(cv_text: str, pack: dict[str, Any]) -> dict[str, Any]:
    """Match CV text deterministically against pack keywords, synonyms, and tracks."""
    folded = _fold(cv_text)
    if not folded:
        return {
            "skills": [],
            "detected_tracks": [],
            "concepts": {},
            "detected_level": "junior",
        }

    # Build canonical term mapping from synonyms.
    canonical_map: dict[str, str] = {}
    groups: dict[str, list[str]] = {}
    for group in pack.get("synonyms") or []:
        if not group:
            continue
        canonical = str(group[0]).strip()
        groups[canonical] = [str(term).strip() for term in group if str(term).strip()]
        for term in groups[canonical]:
            canonical_map[_fold(term)] = canonical

    # Record only skills the CV names; umbrella skills are derived when scoring.
    matcher = SkillMatcher(pack)
    skill_scores: dict[str, int] = {}
    for kw in resume_vocabulary(pack):
        canonical = canonical_map.get(_fold(kw), kw)
        variants = groups.get(canonical, [kw])
        hits = sum(matcher.count(folded, v) for v in variants)
        if hits > 0:
            skill_scores[canonical] = max(skill_scores.get(canonical, 0), hits)

    skills = [
        term
        for term, _ in sorted(skill_scores.items(), key=lambda item: (-item[1], item[0].casefold()))
    ]

    # Score tracks by signal hits.
    track_scores: list[tuple[str, int]] = []
    for track in pack.get("tracks") or []:
        key = str(track.get("key") or "").strip()
        signals = track.get("signals") or []
        hits = sum(_count_term(folded, str(sig)) for sig in signals)
        if key and hits > 0:
            track_scores.append((key, hits))
    track_scores.sort(key=lambda item: (-item[1], item[0]))
    detected_tracks = [key for key, _ in track_scores[:4]]

    # Build lightweight semantic concept evidence entries for top tracks.
    concepts: dict[str, dict[str, Any]] = {}
    lines = [line.strip() for line in cv_text.splitlines() if line.strip()]
    for skill in skills[:6]:
        folded_skill = _fold(skill)
        snippet = next(
            (line[:180] for line in lines if _count_term(_fold(line), skill) > 0),
            f"Mencionado no currículo: {skill}.",
        )
        concept_key = re.sub(r"[^a-z0-9]+", "_", folded_skill).strip("_")
        if concept_key:
            aliases = list(dict.fromkeys([skill.lower(), *[v.lower() for v in groups.get(skill, [])[:3]]]))
            concepts[concept_key] = {
                "aliases": aliases,
                "evidence": [
                    {
                        "source": "CV importado",
                        "text": snippet,
                        "confidence": 0.85,
                    }
                ],
            }

    # Heuristic level detection.
    internship_hints = ("estagio", "estagiario", "graduando", "cursando", "semestre", "bacharelado")
    senior_hints = ("senior", "tech lead", "staff engineer", "principal engineer")
    has_intern_hint = any(_count_term(folded, hint) > 0 for hint in internship_hints)
    has_senior_hint = any(_count_term(folded, hint) > 0 for hint in senior_hints)
    detected_level = "internship" if (has_intern_hint and not has_senior_hint) else "junior"

    return {
        "skills": skills,
        "detected_tracks": detected_tracks,
        "concepts": concepts,
        "detected_level": detected_level,
    }
