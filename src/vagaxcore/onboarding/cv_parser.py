"""Deterministic CV text/PDF/DOCX extraction, matching, and local readability audit."""
from __future__ import annotations

import re
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from pypdf import PdfReader
from pypdf.errors import FileNotDecryptedError, PdfReadError

from vagaxcore.core.areas import area_tracks, areas_for_pack
from vagaxcore.core.query_catalog import SkillMatcher, resume_vocabulary
from vagaxcore.scoring.proficiency import (
    detect_cv_transversal_skills,
    detect_english_requirement,
    detect_excel_requirement,
)

_MAX_DOCX_XML_BYTES = 10 * 1024 * 1024
_EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
_URL_TOKEN_RE = re.compile(r"(?:https?://)?[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?:/[^\s,;)>\]]*)?")
_METRIC_RE = re.compile(r"\b\d+(?:[.,]\d+)?\s*(?:%|mil|k\b|x\b|dias?|meses|anos?|usuarios?|clientes?|projetos?|requisicoes|req/s)", re.I)
_BR_UFS = frozenset({
    "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG",
    "PA", "PB", "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE", "TO",
})
_LOCATION_RE = re.compile(
    r"(?<![A-Za-z])([A-Za-zÀ-ÿ]+(?:[\s'-][A-Za-zÀ-ÿ]+){0,3})\s*(?:,\s*|\s+-\s+|\s*/\s*)([A-Z]{2})(?![A-Za-z0-9/+])"
)
_NON_CITY_WORDS = frozenset({
    "remoto", "hibrido", "presencial", "brasil", "brazil", "sistemas", "dados",
    "software", "design", "python", "java", "node", "react", "docker", "cloud",
    "devops", "seguranca", "curriculo", "experiencia", "formacao", "competencias",
    "habilidades", "resumo", "objetivo", "contato", "senior", "pleno", "junior",
    "estagio", "clt", "pj", "api", "sql", "aws", "gcp", "azure", "linux", "git",
    "excel", "word", "ingles", "portugues",
})
_NON_NAME_WORDS = frozenset({
    "curriculo", "curriculum", "vitae", "resume", "resumo", "objetivo", "perfil",
    "experiencia", "formacao", "competencias", "habilidades", "contato",
    "desenvolvedor", "developer", "engenheiro", "engineer", "analista", "designer",
    "estagiario", "estudante", "senior", "pleno", "junior", "fullstack", "backend",
    "frontend", "dados", "data", "seguranca", "qa", "devops", "cloud", "remoto", "brasil",
})
_NAME_CONNECTORS = frozenset({"de", "da", "do", "dos", "das", "e"})
_NAME_WORD_RE = re.compile(r"^[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ'.-]*$")


def _extract_cv_hosts(cv_text: str) -> set[str]:
    """Parse candidate domain hostnames from URL/domain tokens inside CV text."""
    hosts: set[str] = set()
    for token in _URL_TOKEN_RE.findall(cv_text or ""):
        probe = token if "://" in token else f"https://{token}"
        try:
            host = (urlsplit(probe).hostname or "").lower().removeprefix("www.")
        except ValueError:
            continue
        if host:
            hosts.add(host)
    return hosts


def _has_host(hosts: set[str], domain: str) -> bool:
    return any(h == domain or h.endswith("." + domain) for h in hosts)


def _fold(text: str) -> str:
    folded = unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode("ascii")
    return " ".join(folded.lower().split())


def _local_tag(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


class _NoDoctype(ET.TreeBuilder):
    """Tree builder that refuses documents carrying a DOCTYPE."""

    def doctype(self, name: str, pubid: str | None, system: str | None) -> None:
        raise ValueError("Arquivo .docx rejeitado por conter declarações XML não permitidas.")


def _extract_docx_data(path: Path) -> tuple[str, bool, bool]:
    """Extract paragraph text plus table/textbox indicators from a ``.docx`` file."""
    try:
        with zipfile.ZipFile(path, "r") as zf:
            try:
                info = zf.getinfo("word/document.xml")
            except KeyError as exc:
                raise ValueError("Arquivo .docx inválido: conteúdo principal ausente.") from exc
            if info.file_size > _MAX_DOCX_XML_BYTES:
                raise ValueError("Arquivo .docx excede o limite seguro de leitura.")
            raw_xml = zf.read(info)
    except zipfile.BadZipFile as exc:
        raise ValueError("Arquivo .docx inválido ou corrompido. Salve novamente pelo Word ou LibreOffice.") from exc

    if len(raw_xml) > _MAX_DOCX_XML_BYTES:
        raise ValueError("Arquivo .docx excede o limite seguro de leitura.")

    try:
        # _NoDoctype refuses the declarations entity expansion depends on, in any encoding.
        root = ET.fromstring(raw_xml, parser=ET.XMLParser(target=_NoDoctype()))  # noqa: S314
    except ET.ParseError as exc:
        raise ValueError("Conteúdo XML do .docx inválido ou corrompido.") from exc

    has_tables = False
    has_textboxes = False
    collected: list[list[str]] = []
    stack: list[tuple[ET.Element, list[str] | None]] = [(root, None)]
    while stack:
        elem, current = stack.pop()
        tag = _local_tag(elem.tag)
        if tag in ("Fallback", "pPr"):
            # Fallback repeats the same text box for old Word versions; pPr only holds settings.
            continue
        if tag == "tbl":
            has_tables = True
        elif tag == "txbxContent":
            has_textboxes = True
        elif tag == "p":
            current = []
            collected.append(current)
        elif current is not None:
            if tag == "t":
                current.append(elem.text or "")
            elif tag == "tab":
                current.append(" ")
            elif tag in ("br", "cr"):
                current.append("\n")
        stack.extend((child, current) for child in reversed(elem))

    paragraphs = [line for line in ("".join(parts).strip() for parts in collected) if line]
    return "\n".join(paragraphs).strip(), has_tables, has_textboxes


# A crafted PDF can make text extraction take very long. A CV (even a long Lattes export) or a job
# ad fits well within these limits; anything past them is not read.
MAX_PDF_PAGES = 40
MAX_PDF_TEXT_CHARS = 200_000


def _extract_pdf_text(target: Path) -> str:
    """Extract text from a PDF, unlocking empty user-password files and falling back to layout mode."""
    try:
        reader = PdfReader(str(target))
        if reader.is_encrypted:
            try:
                unlocked = reader.decrypt("")
            except Exception as exc:
                raise ValueError("PDF protegido por senha. Exporte uma cópia sem senha para importar.") from exc
            if not unlocked:
                raise ValueError("PDF protegido por senha. Exporte uma cópia sem senha para importar.")
        pages: list[str] = []
        total = 0
        for index, page in enumerate(reader.pages):
            if index >= MAX_PDF_PAGES or total >= MAX_PDF_TEXT_CHARS:
                break
            try:
                page_text = page.extract_text() or ""
                if not page_text.strip():
                    page_text = page.extract_text(extraction_mode="layout") or ""
            except FileNotDecryptedError as exc:
                raise ValueError("PDF protegido por senha. Exporte uma cópia sem senha para importar.") from exc
            except Exception:
                page_text = ""
            if page_text.strip():
                pages.append(page_text[: MAX_PDF_TEXT_CHARS - total])
                total += len(pages[-1])
    except ValueError:
        raise
    except FileNotDecryptedError as exc:
        raise ValueError("PDF protegido por senha. Exporte uma cópia sem senha para importar.") from exc
    except (PdfReadError, Exception) as exc:
        raise ValueError("PDF inválido ou corrompido. Exporte novamente o currículo.") from exc
    return "\n".join(pages).strip()


def extract_cv_text(path: Path) -> str:
    """Extract plain text from a ``.pdf``, ``.docx``, ``.txt``, or ``.md`` resume file."""
    target = Path(path)
    if not target.exists():
        raise FileNotFoundError(f"CV file not found: {target}")
    suffix = target.suffix.lower()
    if suffix == ".pdf":
        text = _extract_pdf_text(target)
    elif suffix == ".docx":
        text, _has_tables, _has_textboxes = _extract_docx_data(target)
    elif suffix in (".txt", ".md", ".markdown"):
        text = target.read_text(encoding="utf-8", errors="replace").strip()
    else:
        raise ValueError(f"Formato de currículo não suportado: {suffix!r}. Use .pdf, .docx, .txt ou .md.")
    if not text:
        raise ValueError(
            "Nenhum texto extraível no currículo. O VagaXcore não possui OCR; "
            "para PDF digitalizado ou imagem, aplique OCR localmente e revise o texto, "
            "ou forneça um PDF com texto, DOCX, TXT ou Markdown não vazio."
        )
    return text


def _count_term(text_folded: str, term: str) -> int:
    needle = _fold(term)
    if not needle:
        return 0
    pattern = rf"(?<![a-z0-9]){re.escape(needle)}(?![a-z0-9])"
    return len(re.findall(pattern, text_folded))


def _extract_location(cv_text: str) -> tuple[str, str]:
    """Conservatively extract a Brazilian (city, UF) pair from the CV header."""
    lines = [line.strip() for line in (cv_text or "").splitlines() if line.strip()][:15]
    for line in lines:
        for segment in re.split(r"[·|•;—]", line):
            seg = segment.strip()
            if not seg:
                continue
            for match in _LOCATION_RE.finditer(seg):
                city = " ".join(match.group(1).split()).strip(" -'.,")
                uf = match.group(2)
                if uf not in _BR_UFS or not (3 <= len(city) <= 40):
                    continue
                words = city.split()
                if not (1 <= len(words) <= 4) or any(len(w) > 25 for w in words):
                    continue
                if any(_fold(w) in _NON_CITY_WORDS for w in words):
                    continue
                return city, uf
    return "", ""


def _extract_display_name(cv_text: str) -> str:
    """Conservatively extract the candidate's display name from the first 5 non-empty lines."""
    lines = [line.strip() for line in (cv_text or "").splitlines() if line.strip()][:5]
    forbidden_substrings = ("@", "://", ".com", ".br", ".dev", ".io", "|", "/", ":", ",")
    for raw in lines:
        cleaned = " ".join(raw.lstrip("#*-• ").rstrip("#* ").split())
        if not (4 <= len(cleaned) <= 60):
            continue
        lowered = cleaned.lower()
        if any(ch.isdigit() for ch in cleaned) or any(tok in lowered for tok in forbidden_substrings):
            continue
        words = cleaned.split()
        if not (2 <= len(words) <= 5):
            continue
        if not all(_NAME_WORD_RE.match(w) for w in words):
            continue
        folded_words = [_fold(w) for w in words]
        if any(fw in _NON_NAME_WORDS for fw in folded_words):
            continue
        if any(not (fw in _NAME_CONNECTORS or len(w) >= 2) for w, fw in zip(words, folded_words, strict=True)):
            continue
        return cleaned
    return ""


def _query_terms(items: list[Any] | None) -> list[str]:
    terms: list[str] = []
    for item in items or []:
        if isinstance(item, dict):
            terms.extend(str(v) for v in item.values() if str(v).strip())
        elif str(item).strip():
            terms.append(str(item).strip())
    return terms


def detect_area_and_specialty(
    cv_text: str, pack: dict[str, Any], detected_tracks: list[str]
) -> tuple[str, str]:
    """Infer the best matching pack area and specialty (when unambiguous) from CV text."""
    areas = areas_for_pack(pack)
    if not areas:
        return "", ""
    folded = _fold(cv_text)
    if not folded:
        return "", ""
    track_rank = {track: idx for idx, track in enumerate(detected_tracks)}

    area_scores: list[tuple[int, int, dict[str, Any]]] = []
    for area in areas:
        a_tracks = set(area_tracks(area))
        track_score = sum(max(1, 4 - track_rank[t]) for t in a_tracks if t in track_rank)
        raw_terms = list(area.get("signals") or [])
        for sp in area.get("specialties") or []:
            raw_terms.extend(_query_terms(sp.get("queries")))
            raw_terms.extend(str(s) for s in (sp.get("signals") or []))
        seen_terms: set[str] = set()
        term_hits = 0
        for term in raw_terms:
            ft = _fold(str(term))
            if not ft or ft in seen_terms or ft == "design":
                continue
            seen_terms.add(ft)
            if _count_term(folded, str(term)) > 0:
                term_hits += 1
        total = track_score * 2 + term_hits
        area_scores.append((total, track_score, area))

    area_scores.sort(key=lambda item: (item[0], item[1]), reverse=True)
    best_total, _best_track, best_area = area_scores[0]
    if best_total <= 0:
        return "", ""

    area_key = str(best_area.get("key") or "")
    top_tracks = set(detected_tracks[:2])
    specialty_scores: list[tuple[int, str]] = []
    for sp in best_area.get("specialties") or []:
        sp_key = str(sp.get("key") or "")
        if not sp_key:
            continue
        sp_tracks = set(sp.get("tracks") or [])
        t_overlap = len(sp_tracks & top_tracks) * 2
        sp_terms = (
            _query_terms(sp.get("queries"))
            + [str(s) for s in (sp.get("signals") or [])]
            + [str(s) for s in (sp.get("specialty_signals") or [])]
        )
        seen_sp: set[str] = set()
        s_hits = 0
        for term in sp_terms:
            ft = _fold(term)
            if not ft or ft in seen_sp or ft == "design":
                continue
            seen_sp.add(ft)
            if _count_term(folded, term) > 0:
                s_hits += 1
        specialty_scores.append((t_overlap + s_hits, sp_key))

    specialty_scores.sort(key=lambda item: item[0], reverse=True)
    if specialty_scores and specialty_scores[0][0] > 0:
        if len(specialty_scores) == 1 or specialty_scores[0][0] > specialty_scores[1][0]:
            return area_key, specialty_scores[0][1]
    return area_key, ""


def match_cv_against_pack(cv_text: str, pack: dict[str, Any]) -> dict[str, Any]:
    """Match CV text deterministically against pack keywords, synonyms, and tracks."""
    folded = _fold(cv_text)
    if not folded:
        return {
            "skills": [],
            "detected_tracks": [],
            "concepts": {},
            "detected_level": "junior",
            "detected_english_level": "",
            "detected_excel_level": "",
            "detected_area": "",
            "detected_specialty": "",
            "detected_display_name": "",
            "detected_city": "",
            "detected_state_code": "",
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
    existing_folded = {_fold(term) for term in skills}
    for transversal in detect_cv_transversal_skills(cv_text):
        t_folded = _fold(transversal)
        if t_folded not in existing_folded:
            skills.append(transversal)
            existing_folded.add(t_folded)
    detected_english_level = detect_english_requirement(cv_text)
    detected_excel_level = detect_excel_requirement(cv_text)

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
    mid_hints = ("pleno", "mid-level", "mid level")
    senior_hints = ("senior", "tech lead", "staff engineer", "principal engineer")
    has_intern_hint = any(_count_term(folded, hint) > 0 for hint in internship_hints)
    has_mid_hint = any(_count_term(folded, hint) > 0 for hint in mid_hints)
    has_senior_hint = any(_count_term(folded, hint) > 0 for hint in senior_hints)
    if has_senior_hint:
        detected_level = "senior"
    elif has_mid_hint:
        detected_level = "mid"
    elif has_intern_hint:
        detected_level = "internship"
    else:
        detected_level = "junior"

    detected_area, detected_specialty = detect_area_and_specialty(cv_text, pack, detected_tracks)
    detected_display_name = _extract_display_name(cv_text)
    detected_city, detected_state_code = _extract_location(cv_text)

    return {
        "skills": skills,
        "detected_tracks": detected_tracks,
        "concepts": concepts,
        "detected_level": detected_level,
        "detected_english_level": detected_english_level,
        "detected_excel_level": detected_excel_level,
        "detected_area": detected_area,
        "detected_specialty": detected_specialty,
        "detected_display_name": detected_display_name,
        "detected_city": detected_city,
        "detected_state_code": detected_state_code,
    }


def audit_cv_readability(
    cv_text: str,
    *,
    pack: dict[str, Any] | None = None,
    file_format: str = "",
    has_tables: bool = False,
    has_textboxes: bool = False,
) -> dict[str, Any]:
    """Run a transparent local readability checklist (not an ATS simulator)."""
    folded = _fold(cv_text)
    words = re.findall(r"\S+", cv_text or "")
    word_count = len(words)
    non_empty_lines = [line.strip() for line in (cv_text or "").splitlines() if line.strip()]
    fmt = file_format.lower().lstrip(".")
    pack_name = str((pack or {}).get("name") or "").strip().lower()

    checks: list[dict[str, str]] = []

    # 1. Text extraction
    if word_count >= 80:
        checks.append({
            "key": "text_extraction",
            "status": "ok",
            "label": "Texto selecionável",
            "detail": f"{word_count} palavras extraídas localmente.",
        })
    else:
        checks.append({
            "key": "text_extraction",
            "status": "warn",
            "label": "Pouco texto extraído",
            "detail": (
                f"Apenas {word_count} palavra(s) lida(s). Se o arquivo foi exportado do Canva "
                "ou escaneado como imagem, reexporte com texto selecionável."
            ),
        })

    # 2. Core sections
    section_hits = []
    if any(k in folded for k in ("experiencia", "experience", "historico profissional", "projetos", "projects")):
        section_hits.append("experiência/projetos")
    if any(k in folded for k in ("formacao", "educacao", "education", "graduacao", "bacharelado", "curso")):
        section_hits.append("formação")
    if any(k in folded for k in ("competencia", "habilidade", "skills", "tecnologia", "ferramenta")):
        section_hits.append("competências")

    if len(section_hits) >= 2:
        checks.append({
            "key": "sections",
            "status": "ok",
            "label": "Estrutura de seções",
            "detail": f"Seções identificadas: {', '.join(section_hits)}.",
        })
    else:
        checks.append({
            "key": "sections",
            "status": "warn",
            "label": "Estrutura de seções",
            "detail": "Inclua cabeçalhos simples como Experiência, Formação e Competências para facilitar a leitura.",
        })

    # 3. Contact & portfolio/repo links
    hosts = _extract_cv_hosts(cv_text or "")
    has_email = bool(_EMAIL_RE.search(cv_text or ""))
    has_linkedin = _has_host(hosts, "linkedin.com")
    has_portfolio_word = bool(re.search(r"\bportfolio\b", folded))
    is_design = pack_name == "design-br"
    if is_design:
        has_work_link = (
            _has_host(hosts, "behance.net")
            or _has_host(hosts, "dribbble.com")
            or _has_host(hosts, "figma.com")
            or has_portfolio_word
        )
        work_label = "portfólio (Behance, Dribbble ou site)"
    else:
        has_work_link = (
            _has_host(hosts, "github.com")
            or _has_host(hosts, "gitlab.com")
            or _has_host(hosts, "behance.net")
            or has_portfolio_word
        )
        work_label = "GitHub, GitLab ou portfólio"

    if has_email and (has_linkedin or has_work_link):
        found_items = [
            label
            for flag, label in ((has_email, "e-mail"), (has_linkedin, "LinkedIn"), (has_work_link, work_label))
            if flag
        ]
        checks.append({
            "key": "contact_links",
            "status": "ok",
            "label": "Contato e links",
            "detail": f"Encontrado no texto: {', '.join(found_items)}.",
        })
    else:
        missing = []
        if not has_email:
            missing.append("e-mail")
        if not has_linkedin:
            missing.append("LinkedIn")
        if not has_work_link:
            missing.append(work_label)
        checks.append({
            "key": "contact_links",
            "status": "warn",
            "label": "Contato e links",
            "detail": f"Considere incluir no corpo do texto (fora de cabeçalho/rodapé): {', '.join(missing)}.",
        })

    # 4. Formatting risks (tables, textboxes, fragmented multi-column PDF)
    short_lines = sum(1 for line in non_empty_lines if len(line.split()) <= 2)
    fragmented_pdf = fmt == "pdf" and len(non_empty_lines) >= 15 and (short_lines / len(non_empty_lines)) > 0.45
    if has_tables or has_textboxes or fragmented_pdf:
        reasons = []
        if has_tables:
            reasons.append("tabelas no .docx")
        if has_textboxes:
            reasons.append("caixas de texto no .docx")
        if fragmented_pdf:
            reasons.append("muitas linhas curtas (possível layout em colunas no PDF)")
        checks.append({
            "key": "formatting",
            "status": "warn",
            "label": "Atenção à formatação",
            "detail": (
                f"Detectado: {', '.join(reasons)}. Coluna única sem tabelas ou caixas de texto "
                "costuma ser lida com mais fidelidade por sistemas ATS."
            ),
        })
    else:
        checks.append({
            "key": "formatting",
            "status": "ok",
            "label": "Formatação linear",
            "detail": "Sem sinais fortes de tabelas, caixas de texto ou colunas fragmentadas.",
        })

    # 5. Concrete evidence / measurable outcomes
    if _METRIC_RE.search(folded):
        checks.append({
            "key": "concrete_evidence",
            "status": "ok",
            "label": "Evidências concretas",
            "detail": "O texto contém números, prazos ou resultados mensuráveis.",
        })
    else:
        checks.append({
            "key": "concrete_evidence",
            "status": "warn",
            "label": "Evidências concretas",
            "detail": "Quando for verdade na sua experiência, cite resultados concretos (ex.: número de projetos, prazos ou impacto).",
        })

    ok_count = sum(1 for item in checks if item["status"] == "ok")
    return {
        "checks": checks,
        "ok_count": ok_count,
        "total_count": len(checks),
        "word_count": word_count,
        "has_tables": has_tables,
        "has_textboxes": has_textboxes,
    }


def inspect_cv_file(path: Path, pack: dict[str, Any]) -> dict[str, Any]:
    """Extract text, match pack skills, and run the local readability audit."""
    target = Path(path)
    suffix = target.suffix.lower()
    has_tables = False
    has_textboxes = False
    if suffix == ".docx":
        text, has_tables, has_textboxes = _extract_docx_data(target)
        if not text:
            raise ValueError(
                "Nenhum texto extraível no arquivo .docx. Verifique se o conteúdo não está em imagens."
            )
    else:
        text = extract_cv_text(target)

    match = match_cv_against_pack(text, pack)
    audit = audit_cv_readability(
        text,
        pack=pack,
        file_format=suffix,
        has_tables=has_tables,
        has_textboxes=has_textboxes,
    )
    return {"text": text, "match": match, "audit": audit}


def inspect_cv_across_packs(
    path: Path, packs: dict[str, dict[str, Any]], preferred_pack: str
) -> dict[str, Any]:
    """Extract CV text once, evaluate every pack, and return the strongest match."""
    target = Path(path)
    suffix = target.suffix.lower()
    has_tables = False
    has_textboxes = False
    if suffix == ".docx":
        text, has_tables, has_textboxes = _extract_docx_data(target)
        if not text:
            raise ValueError(
                "Nenhum texto extraível no arquivo .docx. Verifique se o conteúdo não está em imagens."
            )
    else:
        text = extract_cv_text(target)

    best_pack_key = preferred_pack
    best_match: dict[str, Any] | None = None
    best_score: tuple[int, int] = (-1, -1)
    for pack_key, pack_data in packs.items():
        match = match_cv_against_pack(text, pack_data)
        score = (
            len(match["skills"]) * 3
            + len(match["detected_tracks"]) * 2
            + (2 if match["detected_area"] else 0),
            1 if pack_key == preferred_pack else 0,
        )
        if score > best_score:
            best_score = score
            best_pack_key = pack_key
            best_match = match

    if best_match is None or not best_match.get("skills"):
        best_pack_key = preferred_pack
        best_match = match_cv_against_pack(text, packs[preferred_pack])

    audit = audit_cv_readability(
        text,
        pack=packs[best_pack_key],
        file_format=suffix,
        has_tables=has_tables,
        has_textboxes=has_textboxes,
    )
    return {"pack": best_pack_key, "text": text, "match": best_match, "audit": audit}
