"""Builders for fictional resumes in the file formats the app reads."""
from __future__ import annotations

import io
import zipfile
from html import escape

_NS = (
    'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
    'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"'
)


def paragraphs(lines: list[str]) -> str:
    return "".join(f"<w:p><w:r><w:t>{escape(line)}</w:t></w:r></w:p>" for line in lines)


def docx_bytes(lines: list[str], *, extra: str = "", parts: dict[str, str] | None = None) -> bytes:
    """Build a ``.docx``; ``extra`` is raw body XML and ``parts`` maps other file names to raw XML."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("word/document.xml", f"<w:document {_NS}><w:body>{paragraphs(lines)}{extra}</w:body></w:document>")
        for name, xml in (parts or {}).items():
            zf.writestr(name, xml)
    return buf.getvalue()


def docx_part(tag: str, lines: list[str]) -> str:
    return f"<w:{tag} {_NS}>{paragraphs(lines)}</w:{tag}>"


def pdf_bytes(pages: list[list[tuple[int, int, str]]]) -> bytes:
    """Build a PDF from pages of ``(x, y, text)``, drawn in the given order."""
    from pypdf import PdfWriter
    from pypdf.generic import DictionaryObject, NameObject, StreamObject

    writer = PdfWriter()
    font = writer._add_object(DictionaryObject({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"),
        NameObject("/Encoding"): NameObject("/WinAnsiEncoding"),
    }))
    for items in pages:
        page = writer.add_blank_page(width=612, height=792)
        page[NameObject("/Resources")] = DictionaryObject({
            NameObject("/Font"): DictionaryObject({NameObject("/F1"): font}),
        })
        drawn = []
        for x, y, text in items:
            safe = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            drawn.append(f"BT /F1 10 Tf {x} {y} Td ({safe}) Tj ET")
        stream = StreamObject()
        stream._data = "\n".join(drawn).encode("cp1252")
        page[NameObject("/Contents")] = writer._add_object(stream)
    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()


def pdf_lines(lines: list[str], *, per_page: int = 48) -> bytes:
    """Build a single-column PDF."""
    chunks = [lines[i : i + per_page] for i in range(0, len(lines), per_page)]
    return pdf_bytes([[(50, 750 - 15 * row, line) for row, line in enumerate(chunk)] for chunk in chunks])
