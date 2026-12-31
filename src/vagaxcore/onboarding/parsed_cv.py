"""Single resume reader: file facts first, then where, when and how each skill was used."""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pypdf import PdfReader
from pypdf.errors import FileNotDecryptedError, PdfReadError

MAX_DOCX_XML_BYTES = 10 * 1024 * 1024
MAX_DOCX_SIDE_PARTS = 12
_DOCX_SIDE_PART = re.compile(r"word/(header|footer)\d*\.xml")


# Every field holding resume text has repr=False, so a log line or a traceback never shows it.
@dataclass(frozen=True)
class CvFile:
    """What the file itself says, before any interpretation."""

    format: str
    size_bytes: int
    text: str = field(repr=False)
    pages: tuple[str, ...] = field(repr=False)
    header_text: str = field(default="", repr=False)
    footer_text: str = field(default="", repr=False)
    has_tables: bool = False
    has_textboxes: bool = False


def _local_tag(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


class _NoDoctype(ET.TreeBuilder):
    """Tree builder that refuses documents carrying a DOCTYPE."""

    def doctype(self, name: str, pubid: str | None, system: str | None) -> None:
        raise ValueError("Arquivo .docx rejeitado por conter declarações XML não permitidas.")


def _parse_docx_part(archive: zipfile.ZipFile, info: zipfile.ZipInfo) -> ET.Element:
    if info.file_size > MAX_DOCX_XML_BYTES:
        raise ValueError("Arquivo .docx excede o limite seguro de leitura.")
    raw_xml = archive.read(info)
    if len(raw_xml) > MAX_DOCX_XML_BYTES:
        raise ValueError("Arquivo .docx excede o limite seguro de leitura.")
    # _NoDoctype refuses the declarations entity expansion depends on, in any encoding.
    return ET.fromstring(raw_xml, parser=ET.XMLParser(target=_NoDoctype()))  # noqa: S314


def _docx_text(root: ET.Element) -> tuple[str, bool, bool]:
    """Return the text of one part, and whether it has tables or text boxes."""
    has_tables = False
    has_textboxes = False
    collected: list[list[str]] = []
    stack: list[tuple[ET.Element, list[str] | None]] = [(root, None)]
    while stack:
        elem, current = stack.pop()
        tag = _local_tag(elem.tag)
        if tag == "pPr":
            continue  # Only holds settings.
        children = list(elem)
        if tag == "AlternateContent" and any(_local_tag(child.tag) == "Choice" for child in children):
            # Fallback repeats the same text box for old Word versions.
            children = [child for child in children if _local_tag(child.tag) != "Fallback"]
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
        stack.extend((child, current) for child in reversed(children))

    paragraphs = [line for line in ("".join(parts).strip() for parts in collected) if line]
    return "\n".join(paragraphs).strip(), has_tables, has_textboxes


def _read_docx(path: Path) -> dict[str, Any]:
    side_text: dict[str, list[str]] = {"header": [], "footer": []}
    try:
        with zipfile.ZipFile(path, "r") as archive:
            try:
                main = archive.getinfo("word/document.xml")
            except KeyError as exc:
                raise ValueError("Arquivo .docx inválido: conteúdo principal ausente.") from exc
            text, has_tables, has_textboxes = _docx_text(_parse_docx_part(archive, main))
            side_parts = [info for info in archive.infolist() if _DOCX_SIDE_PART.fullmatch(info.filename)]
            for info in side_parts[:MAX_DOCX_SIDE_PARTS]:
                try:
                    side = _docx_text(_parse_docx_part(archive, info))[0]
                except ET.ParseError:
                    continue
                if side:
                    side_text[_DOCX_SIDE_PART.fullmatch(info.filename)[1]].append(side)
    except zipfile.BadZipFile as exc:
        raise ValueError("Arquivo .docx inválido ou corrompido. Salve novamente pelo Word ou LibreOffice.") from exc
    except ET.ParseError as exc:
        raise ValueError("Conteúdo XML do .docx inválido ou corrompido.") from exc
    return {
        "text": text,
        "has_tables": has_tables,
        "has_textboxes": has_textboxes,
        "header_text": "\n".join(side_text["header"]),
        "footer_text": "\n".join(side_text["footer"]),
    }


# A crafted PDF can make text extraction take very long. A CV (even a long Lattes export) or a job
# ad fits well within these limits; anything past them is not read.
MAX_PDF_PAGES = 40
MAX_PDF_TEXT_CHARS = 200_000
MAX_PDF_BYTES = 20 * 1024 * 1024


def _read_pdf_pages(target: Path) -> tuple[str, ...]:
    """Extract text from a PDF, unlocking empty user-password files and falling back to layout mode."""
    if target.stat().st_size > MAX_PDF_BYTES:
        raise ValueError("PDF grande demais para ler com segurança. Exporte uma versão menor.")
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
    return tuple(pages)


def read_cv_file(path: Path) -> CvFile:
    """Read a ``.pdf``, ``.docx``, ``.txt`` or ``.md`` file; ``text`` is empty when nothing can be read."""
    target = Path(path)
    if not target.exists():
        raise FileNotFoundError(f"CV file not found: {target}")
    suffix = target.suffix.lower()
    pages: tuple[str, ...] = ()
    if suffix == ".pdf":
        pages = _read_pdf_pages(target)
        details: dict[str, Any] = {"text": "\n".join(pages).strip()}
    elif suffix == ".docx":
        details = _read_docx(target)
    elif suffix in (".txt", ".md", ".markdown"):
        details = {"text": target.read_text(encoding="utf-8", errors="replace").strip()}
    else:
        raise ValueError(f"Formato de currículo não suportado: {suffix!r}. Use .pdf, .docx, .txt ou .md.")
    return CvFile(
        format=suffix.lstrip("."),
        size_bytes=target.stat().st_size,
        pages=pages or (details["text"],),
        **details,
    )
