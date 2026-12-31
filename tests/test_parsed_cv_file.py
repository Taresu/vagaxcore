"""File layer of the resume reader: formats, limits and what stays private."""
from __future__ import annotations

from pathlib import Path

import pytest
from cv_samples import docx_bytes, docx_part, paragraphs, pdf_lines

from vagaxcore.onboarding import parsed_cv
from vagaxcore.onboarding.parsed_cv import read_cv_file


def _write(path: Path, content: bytes) -> Path:
    path.write_bytes(content)
    return path


def _box(choice: str = "", fallback: str = "") -> str:
    parts = f"<mc:Choice><w:txbxContent>{paragraphs([choice])}</w:txbxContent></mc:Choice>" if choice else ""
    parts += f"<mc:Fallback><w:txbxContent>{paragraphs([fallback])}</w:txbxContent></mc:Fallback>" if fallback else ""
    return f"<w:p><w:r><mc:AlternateContent>{parts}</mc:AlternateContent></w:r></w:p>"


def test_file_facts(tmp_path: Path) -> None:
    content = pdf_lines([f"linha {i}" for i in range(60)])
    file = read_cv_file(_write(tmp_path / "cv.PDF", content))
    assert (file.format, file.size_bytes, len(file.pages)) == ("pdf", len(content), 2)
    assert "linha 59" in file.pages[1] and "linha 59" in file.text


def test_docx_header_and_footer_are_kept_apart(tmp_path: Path) -> None:
    parts = {
        "word/header1.xml": docx_part("hdr", ["ana@example.com"]),
        "word/footer2.xml": docx_part("ftr", ["Página 1"]),
    }
    file = read_cv_file(_write(tmp_path / "cv.docx", docx_bytes(["Ana Exemplo"], parts=parts)))
    assert (file.text, file.header_text, file.footer_text) == ("Ana Exemplo", "ana@example.com", "Página 1")


def test_text_box_uses_choice_and_falls_back_only_without_it(tmp_path: Path) -> None:
    both = read_cv_file(_write(tmp_path / "a.docx", docx_bytes([], extra=_box("Figma", "Figma"))))
    old = read_cv_file(_write(tmp_path / "b.docx", docx_bytes([], extra=_box(fallback="Figma"))))
    assert (both.text, old.text) == ("Figma", "Figma")
    assert both.has_textboxes and old.has_textboxes


@pytest.mark.parametrize("part", ["word/header1.xml", "word/footer1.xml"])
def test_every_docx_part_refuses_doctype_and_oversize(tmp_path: Path, part: str, monkeypatch: pytest.MonkeyPatch) -> None:
    doctype = '<!DOCTYPE d [<!ENTITY a "x">]><w:hdr xmlns:w="x"/>'
    with pytest.raises(ValueError, match="não permitidas"):
        read_cv_file(_write(tmp_path / "a.docx", docx_bytes(["Ana"], parts={part: doctype})))
    monkeypatch.setattr(parsed_cv, "MAX_DOCX_XML_BYTES", 2000)
    with pytest.raises(ValueError, match="limite seguro"):
        read_cv_file(_write(tmp_path / "b.docx", docx_bytes(["Ana"], parts={part: docx_part("hdr", ["x" * 3000])})))


def test_broken_header_does_not_block_the_resume(tmp_path: Path) -> None:
    file = read_cv_file(_write(tmp_path / "cv.docx", docx_bytes(["Ana"], parts={"word/header1.xml": "<w:hdr"})))
    assert (file.text, file.header_text) == ("Ana", "")


def test_pdf_above_the_size_limit_is_refused_before_parsing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(parsed_cv, "MAX_PDF_BYTES", 100)
    monkeypatch.setattr(parsed_cv, "PdfReader", lambda *_: pytest.fail("parsed an oversized file"))
    with pytest.raises(ValueError, match="grande demais"):
        read_cv_file(_write(tmp_path / "cv.pdf", pdf_lines(["Ana"])))


def test_repr_never_shows_resume_text(tmp_path: Path) -> None:
    parts = {"word/header1.xml": docx_part("hdr", ["segredo-topo"])}
    file = read_cv_file(_write(tmp_path / "cv.docx", docx_bytes(["segredo-corpo"], parts=parts)))
    assert "segredo" not in f"{file!r} {file}"
