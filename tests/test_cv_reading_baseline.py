"""The text read from a resume file must stay the same while the reader is reorganized."""
from __future__ import annotations

from pathlib import Path

import pytest
from cv_samples import docx_bytes, paragraphs, pdf_lines

from vagaxcore.core.config import load_pack
from vagaxcore.onboarding.cv_parser import extract_cv_text, inspect_cv_file

REPO_ROOT = Path(__file__).resolve().parents[1]
LINES = [
    "Ana Exemplo",
    "Experiência",
    "Desenvolvedora Python – jan/2023 a atual",
    "APIs com FastAPI e Docker.",
    "Formação",
    "Sistemas de Informação (2022)",
]


@pytest.mark.parametrize("example", ["tech-junior", "tech-estagio", "tech-seguranca", "design-ux-ui"])
def test_markdown_resume_is_read_as_written(example: str) -> None:
    path = REPO_ROOT / "examples" / example / "sample_cv.md"
    assert extract_cv_text(path) == path.read_text(encoding="utf-8").strip()


def test_docx_and_pdf_keep_one_line_per_paragraph(tmp_path: Path) -> None:
    docx, pdf = tmp_path / "cv.docx", tmp_path / "cv.pdf"
    docx.write_bytes(docx_bytes(LINES))
    pdf.write_bytes(pdf_lines(LINES))
    assert extract_cv_text(docx) == "\n".join(LINES)
    assert [line.strip() for line in extract_cv_text(pdf).splitlines()] == LINES


def test_docx_marks_tables_and_text_boxes(tmp_path: Path) -> None:
    table = f"<w:tbl><w:tr><w:tc>{paragraphs(['SQL'])}</w:tc></w:tr></w:tbl>"
    box = f"<w:txbxContent>{paragraphs(['Git'])}</w:txbxContent>"
    path = tmp_path / "cv.docx"
    path.write_bytes(docx_bytes(LINES, extra=table + box))
    inspected = inspect_cv_file(path, load_pack("tech-br"))
    assert inspected["text"] == "\n".join([*LINES, "SQL", "Git"])
    assert (inspected["audit"]["has_tables"], inspected["audit"]["has_textboxes"]) == (True, True)
    assert set(inspected["match"]["skills"]) >= {"python", "fastapi", "docker", "sql", "git"}


@pytest.mark.parametrize(
    ("name", "content", "message"),
    [
        ("cv.docx", docx_bytes([]), "Nenhum texto extraível no arquivo .docx"),
        ("cv.txt", b"  \n", "Nenhum texto extraível no currículo"),
        ("cv.odt", b"x", "Formato de currículo não suportado"),
    ],
)
def test_unreadable_files_keep_their_messages(tmp_path: Path, name: str, content: bytes, message: str) -> None:
    path = tmp_path / name
    path.write_bytes(content)
    with pytest.raises(ValueError, match=message):
        inspect_cv_file(path, load_pack("tech-br"))
