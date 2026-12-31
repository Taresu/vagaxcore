"""Single resume reader: file facts first, then where, when and how each skill was used."""
from __future__ import annotations

import re
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field, replace
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Any

from pypdf import PdfReader
from pypdf.errors import FileNotDecryptedError, PdfReadError

from vagaxcore.core.query_catalog import SkillMatcher, resume_vocabulary
from vagaxcore.scoring.proficiency import detect_cv_transversal_skills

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


@dataclass(frozen=True)
class CvDate:
    """A month, or only a year when the resume says no more than that."""

    year: int
    month: int | None = None

    @property
    def precision(self) -> str:
        return "month" if self.month else "year"


@dataclass(frozen=True)
class CvEntry:
    """One job, project, course or certificate. Dates that cannot be trusted stay empty."""

    section: str
    title: str = field(default="", repr=False)
    start: CvDate | None = None
    end: CvDate | None = None
    current: bool = False


@dataclass(frozen=True)
class CvLine:
    text: str = field(repr=False)
    section: str
    entry: int | None = None
    mixed: bool = False  # Under a heading such as "Experiência e projetos".


@dataclass(frozen=True)
class ParsedCV:
    """The resume split by section. Text under no known heading stays in ``unscoped``."""

    file: CvFile
    lines: tuple[CvLine, ...] = field(repr=False)
    entries: tuple[CvEntry, ...] = ()

    @property
    def sections(self) -> dict[str, str]:
        found: dict[str, list[str]] = {}
        for line in self.lines:
            found.setdefault(line.section, []).append(line.text)
        return {name: "\n".join(texts) for name, texts in found.items()}


@dataclass(frozen=True)
class SkillMention:
    """One place where a skill appears. ``section`` is empty when the place is unknown."""

    skill: str
    section: str
    entry: CvEntry | None = None
    declared_level: str = ""  # "initial", "practical" or "strong", only when written.
    snippet: str = field(default="", repr=False)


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


# --- Sections ---------------------------------------------------------------------------------

UNSCOPED = "unscoped"
SNIPPET_CHARS = 180
_MAX_HEADING_CHARS = 60
_MAX_ENTRY_CHARS = 120

_SKILL_NOUN = (
    r"(?:competencias?|habilidades?|conhecimentos?|qualificacoes|tecnologias?|ferramentas|skills?|stack|aptidoes|especialidades)"
)
_HEADINGS: dict[str, re.Pattern[str]] = {
    name: re.compile(pattern)
    for name, pattern in {
        "experience": (
            r"(?:minhas? |principais )?(?:experiencias?|vivencias?)"
            r"(?: (?:profissional|profissionais|de trabalho|relevantes?|anteriores|praticas?|e projetos))*"
            r"|(?:historico|trajetoria|atuacao|percurso) profissional|carreira|empregos?(?: anteriores)?|estagios?"
            r"|(?:work|professional|relevant|employment) (?:experience|history)|experience|employment"
            r"|trabalhos? voluntarios?|voluntariado|volunteering|volunteer (?:experience|work)"
        ),
        "projects": (
            r"(?:meus |principais )?projetos?"
            r"(?: (?:pessoais|academicos|relevantes|profissionais|proprios|praticos|selecionados|desenvolvidos|em destaque"
            r"|open source|de codigo aberto|e portfolio))*"
            r"|(?:personal |side |selected |academic |key |open source )?projects|portfolio(?: e projetos)?"
        ),
        "skills": (
            rf"(?:principais |minhas )?{_SKILL_NOUN}"
            rf"(?:(?: e | & |, |/| )(?:{_SKILL_NOUN}|tecnic[ao]s?|tecnologicas|profissionais|comportamentais|interpessoais|de software))*"
            r"|informatica|(?:hard|soft|technical|core|key|top) (?:skills|competencies)|tech(?:nical)? stack|technologies|tools"
        ),
        "certifications": (
            r"(?:cursos (?:e|&) )?certifica(?:do|dos|cao|coes)(?: (?:e|&) (?:cursos|licencas))?|licencas e certificados"
            r"|certifications?|certificates|licenses (?:and|&) certifications"
        ),
        "education": (
            r"formac(?:ao|oes)(?: (?:academica|complementar|profissional|e cursos|e certificacoes))*|educacao|escolaridade|graduacao"
            r"|cursos?(?: (?:complementares|extracurriculares|livres|online))?|experiencias? academicas?"
            r"|education|academic (?:background|history)"
        ),
        "other": (
            r"(?:resumo|perfil|objetivo)(?: profissional)?|sobre(?: mim)?|(?:professional )?(?:summary|profile|objective)|about(?: me)?"
            r"|idiomas?|linguas|languages|contatos?|contact|dados pessoais|informac(?:ao|oes) (?:adicionais|pessoais|complementares)"
            r"|interesses|interests|hobbies|premios(?: e reconhecimentos)?|(?:honors[ -&]+)?awards|publicacoes|publications"
            r"|palestras(?: e eventos)?|eventos|referencias|references|atividades (?:extracurriculares|complementares)"
            r"|links|redes sociais|disponibilidade"
        ),
    }.items()
}
_BULLET = re.compile(r"\s*(?:[-•*●▪‣◦·–—➢✓]|\d{1,2}[.)])\s+")
_MARKDOWN_LEVEL = re.compile(r"\s*(#{1,6})\s+")
_WITH_ENTRIES = frozenset({"experience", "projects", "education", "certifications"})


@lru_cache(maxsize=4096)
def _flat_char(char: str) -> str:
    if unicodedata.category(char) == "Pd" or char == "−":
        return "-"
    if char.isspace():
        return " "
    base = unicodedata.normalize("NFKD", char)[0].lower()
    return base if len(base) == 1 else char


def _flat(text: str) -> str:
    """Lowercase and drop accents without changing the length, so positions match the original."""
    return "".join(map(_flat_char, text))


def _strip_marks(text: str) -> str:
    """Drop Markdown marks around a heading or title."""
    return _MARKDOWN_LEVEL.sub("", text).strip().strip("*_").strip()


@dataclass(frozen=True)
class _Heading:
    section: str
    level: int
    colon: bool
    indented: bool
    mixed: bool


def _heading(line: str) -> _Heading | None:
    """Read a line that holds only the name of a section; prose and list items never count."""
    if len(line) > _MAX_HEADING_CHARS or _BULLET.match(line):
        return None
    name = _strip_marks(line)
    colon = name.endswith(":")
    flat = " ".join(_flat(name.rstrip(":").strip("*_ ")).split())
    for section, pattern in _HEADINGS.items():
        if pattern.fullmatch(flat):
            mark = _MARKDOWN_LEVEL.match(line)
            return _Heading(
                section, len(mark[1]) if mark else 0, colon, line[:1].isspace(),
                section == "experience" and flat.endswith("e projetos"),
            )
    return None


def _inside_job(heading: _Heading, current: _Heading | None) -> bool:
    """Whether "Projetos" or "Tecnologias" is a label inside a job and not a section of the resume."""
    if current is None or current.section != "experience" or heading.section not in ("projects", "skills"):
        return False
    deeper = bool(current.level and (heading.level > current.level or not heading.level))
    return deeper or (heading.colon and not current.colon) or (heading.indented and not current.indented)


# --- Periods ----------------------------------------------------------------------------------

_MONTHS = {
    name: number
    for number, names in enumerate(
        ("jan", "fev feb", "mar", "abr apr", "mai may", "jun", "jul", "ago aug", "set sep", "out oct", "nov", "dez dec"), 1
    )
    for name in names.split()
}
_MONTH = (
    r"(?:janeiro|january|jan|fevereiro|february|fev|feb|marco|march|mar|abril|april|abr|apr|maio|mai|may|junho|june|jun"
    r"|julho|july|jul|agosto|august|ago|aug|setembro|september|sept|set|sep|outubro|october|out|oct|novembro|november|nov"
    r"|dezembro|december|dez|dec)"
)
_DATE = (
    rf"(?<![\w/.])(?:{_MONTH}\.?(?:\s*/\s*|\s*-\s*|\s+de\s+|,?\s+)\d{{4}}|{_MONTH}/\d{{2}}"
    r"|(?:\d{1,2}[/.])?\d{1,2}[/.]\d{4}|(?:19|20)\d{2})"
    # A dash may lead to another date, as in "2023-2025", but not to the rest of "2023-05-10".
    r"(?![\w/]|\.\d|-(?!(?:\d{1,2}/\d{4}|(?:19|20)\d{2})(?!\d))\d)"
)
_NOW = r"(?:atual(?:mente)?|present|presente|current|hoje|(?:o )?momento(?: atual)?|now|today|em andamento)\b"
_TO = r"(?:\s*-+\s*|\s+(?:a|ate|to|until)\s+|\s*\(\s*(?=em andamento))"
_RANGE = re.compile(rf"(?P<de>\bde\s+)?(?P<start>{_DATE}){_TO}(?:(?P<now>{_NOW})|(?P<end>{_DATE}))")
_SINCE = re.compile(rf"\b(?:desde|since|a partir de)\s+(?P<start>{_DATE})")
_SINGLE = re.compile(rf"(?P<start>{_DATE})")
_OPEN_RANGE = re.compile(rf"{_DATE}(?:\s*-+|\s+(?:a|ate|to|until))$")
_ENDS_IN_DATE = re.compile(rf"{_DATE}\s*$")
_RANGE_END = re.compile(rf"\s*(?:{_NOW}|{_DATE})\W*$")
_RANGE_TAIL = re.compile(rf"\s*-+\s*(?:{_NOW}|{_DATE})\W*$")
_DURATION = re.compile(r"\(?\b\d+ (?:anos?|years?|yrs?|mes(?:es)?|months?|mos?)\b(?:(?: e|,)? \d+ (?:mes(?:es)?|months?|mos?)\b)?\)?")
_ROLE = re.compile(
    r"(?:pessoa |lider |head |tech lead|senior |junior )*(?:desenvolvedor|programador|engenheir|analista|arquitet|cientista|consultor"
    r"|coordenador|gerente|especialista|assistente|auxiliar|tecnic[oa] |estagi|trainee|designer|diretor|pesquisador|administrador"
    r"|developer|engineer|analyst|architect|scientist|consultant|manager|intern\b|freelanc|motion |product |ux |ui )"
)
_SEPARATORS = " \t|,;:-–—·•()[]/*_"
_LOOSE = r"[\s,;|:\-–—]"
_EMPTY_BRACKETS = re.compile(rf"[(\[]{_LOOSE}*[)\]]")
_BRACKET_GAPS = re.compile(rf"(?<=[(\[]){_LOOSE}+|(?<!{_LOOSE}){_LOOSE}+(?=[)\]])")
_BOLD = re.compile(r"\*\*(?=[^\s*])([^*]{1,200})(?<!\s)\*\*")


@dataclass(frozen=True)
class _Period:
    start: CvDate | None
    end: CvDate | None
    current: bool
    title: str  # What is left of the line.


def _to_date(text: str, today: date) -> CvDate | None:
    year_text = re.search(r"\d+$", text)[0]
    year = int(year_text) + (2000 if len(year_text) == 2 else 0)
    if not 1950 <= year <= today.year + 15:
        return None
    if text[0].isalpha():
        return CvDate(year, _MONTHS[text[:3]])
    numbers = re.split(r"[/.]", text)
    if len(numbers) == 1:
        return CvDate(year)
    month = int(numbers[-2])
    return CvDate(year, month) if 1 <= month <= 12 else None


def _after(first: CvDate, second: CvDate) -> bool:
    """Whether ``first`` is surely later than ``second``."""
    return (first.year, first.month or 1) > (second.year, second.month or 12)


def _without_loose_marks(title: str) -> str:
    """Clean what a removed date leaves behind, keeping brackets that still hold text, as in "Dev (Remoto)"."""
    title = _BRACKET_GAPS.sub("", _EMPTY_BRACKETS.sub(" ", title))
    paired = title.count("(") == title.count(")") and title.count("[") == title.count("]")
    return " ".join(title.split()).strip(_SEPARATORS.translate({ord(mark): None for mark in "()[]"}) if paired else _SEPARATORS)


def _period(line: str, today: date) -> _Period | None:
    """Read the period of a title line. Dates inside a sentence are not a period."""
    if len(line) > _MAX_ENTRY_CHARS:
        return None
    flat = _flat(line)
    found = _RANGE.search(flat) or _SINCE.search(flat)
    before = flat[: found.start()].strip() if found else ""
    if found:
        in_sentence = "de" in found.groupdict() and found["de"] or found.re is _SINCE
        if in_sentence and before and before[-1] not in "|,;:-(":
            return None
    else:
        found = _SINGLE.search(flat)
        if not found:
            return None
        before, after = flat[: found.start()].strip(), flat[found.end() :].strip()
        if (before and before[-1] not in "|,;:-(") or (after and after[0] not in "|,;:-)"):
            return None
    title = " ".join((line[: found.start()], line[found.end() :]))
    if _strip_marks(title).endswith((".", ";")) and len(title.split()) > 4:
        return None
    for duration in reversed(list(_DURATION.finditer(_flat(title)))):
        title = title[: duration.start()] + title[duration.end() :]
    title = _without_loose_marks(_MARKDOWN_LEVEL.sub("", title))
    if _flat(title) in ("periodo", "data", "datas", "period", "date", "dates", "duracao"):
        title = ""

    groups = found.groupdict()
    limit = CvDate(today.year, today.month)
    start = _to_date(groups["start"], today)
    now = bool(groups.get("now")) or found.re is _SINCE
    end = start if found.re is _SINGLE else _to_date(groups["end"], today) if groups.get("end") else None
    if start is None or (end is None and not now) or _after(start, limit) or (end and _after(start, end)):
        return _Period(None, None, False, title)
    if end and _after(end, limit):
        end, now = None, True  # Still going, with a planned end.
    return _Period(start, end, now, title)


def _month_number(value: CvDate, month_if_unknown: int) -> int:
    return value.year * 12 + (value.month or month_if_unknown) - 1


def months_in(entries: Iterable[CvEntry], today: date, *, section: str = "experience") -> int:
    """Count the distinct months covered by the entries of one section, first and last included.

    A date with only the year counts from its middle: 2023 to 2024 is 12 months, 2024 alone is 6.
    """
    months: set[int] = set()
    limit = today.year * 12 + today.month - 1
    for entry in entries:
        if entry.section != section or entry.start is None or (entry.end is None and not entry.current):
            continue
        same_year = entry.end == entry.start and entry.start.month is None
        last = _month_number(entry.end, 9 if same_year else 6) if entry.end else limit
        last = min(last, limit)
        months.update(range(min(_month_number(entry.start, 4 if same_year else 7), last), last + 1))
    return len(months)


# --- Entries ----------------------------------------------------------------------------------


def _joined_lines(text: str) -> Iterator[str]:
    """Yield the lines, joining a period that was broken in two."""
    pending: str | None = None
    for line in text.splitlines():
        if pending is not None and len(pending) <= _MAX_ENTRY_CHARS and len(line) <= _MAX_ENTRY_CHARS:
            before, flat = _flat(pending).rstrip(), _flat(line)
            if (_OPEN_RANGE.search(before) and _RANGE_END.match(flat)) or (
                _ENDS_IN_DATE.search(before) and _RANGE_TAIL.match(flat)
            ):
                pending = f"{pending.rstrip()} {line.strip()}"
                continue
        if pending is not None:
            yield pending
        pending = line
    if pending is not None:
        yield pending


def _looks_like_title(line: str) -> bool:
    text = _strip_marks(line)
    return bool(
        text and not _BULLET.match(line) and len(text.split()) <= 10 and not text[0].islower() and text[-1] not in ".;,:"
    )


class _EntryReader:
    """Group the lines of one section into entries. A line whose owner is unclear gets none."""

    def __init__(self, section: str, mixed: bool, today: date, entries: list[CvEntry]) -> None:
        self.section, self.mixed, self.today, self.entries = section, mixed, today, entries
        self.lines: list[tuple[str, int | None]] = []
        self.dates_first: bool | None = None
        self.needs_title = self.needs_dates = False
        self.has_body = False
        self.title_size = 0  # Title lines of the first job, where they are certain.

    def _open(self, title: str, period: _Period | None) -> int:
        section = self.section
        if self.mixed and re.match(r"(?:projetos?|projects?)\b", _flat(title)):
            section = "projects"
        dates = (period.start, period.end, period.current) if period else (None, None, False)
        self.entries.append(CvEntry(section, title, *dates))
        self.has_body = False
        return len(self.entries) - 1

    def _title_before(self) -> list[int]:
        """Positions of the title lines right above a line that has only dates."""
        found: list[int] = []
        for position in range(len(self.lines) - 1, -1, -1):
            text, owner = self.lines[position]
            if not text.strip() and not found:
                continue
            if len(found) == 3 or not _looks_like_title(text) or (owner is not None and not self.has_body):
                break
            found.append(position)
        return found

    def _joined_title(self, positions: list[int]) -> str:
        texts = [_strip_marks(self.lines[position][0]) for position in reversed(positions)]
        return " / ".join(text for text in texts if not _DURATION.fullmatch(_flat(text)))

    def _starts_undated_job(self, line: str) -> bool:
        """A new title without dates must not inherit the period of the job above."""
        after_sentence = self.lines[-1][0].rstrip().endswith((".", ";"))
        return _looks_like_title(line) and (after_sentence or bool(_ROLE.match(_flat(_strip_marks(line)))))

    def add(self, line: str) -> None:
        current = self.lines[-1][1] if self.lines else None
        bullet = bool(_BULLET.match(line))
        if self.section not in _WITH_ENTRIES or not line.strip():
            self.lines.append((line, current))
            return
        period = None
        if not bullet or self.section != "experience":
            period = _period(_BULLET.sub("", line, count=1) if bullet else line, self.today)
        if _MARKDOWN_LEVEL.match(line):
            title = period.title if period else _strip_marks(line)
            self.lines.append((line, self._open(title, period)))
            self.needs_title, self.needs_dates = False, period is None
        elif period and not period.title:
            self._add_dates(line, period, current)
        elif period:
            # The line above may be the company of this job or the last line of the previous one.
            if self.has_body and self.lines and _looks_like_title(self.lines[-1][0]):
                self.lines[-1] = (self.lines[-1][0], None)
            self.lines.append((line, self._open(period.title, period)))
            self.needs_title = self.needs_dates = False
        else:
            if not bullet and self.section == "experience" and self.has_body and self._starts_undated_job(line):
                self.lines.append((line, None))
                return
            if self.needs_title and not bullet and current is not None:
                self.entries[current] = replace(self.entries[current], title=_strip_marks(line))
            else:
                self.has_body = True
            self.needs_title = False
            self.lines.append((line, current))

    def _add_dates(self, line: str, period: _Period, current: int | None) -> None:
        if self.needs_dates and current is not None and not self.has_body:
            self.entries[current] = replace(
                self.entries[current], start=period.start, end=period.end, current=period.current
            )
            self.lines.append((line, current))
            self.needs_dates = False
            return
        if self.dates_first is None:
            self.dates_first = not any(text.strip() for text, _ in self.lines)
        self.needs_dates = False
        if self.dates_first:
            self.lines.append((line, self._open("", period)))
            self.needs_title = True
            return
        above = self._title_before()
        title = self._joined_title(above)
        first = above[-1] if above else len(self.lines)
        # Without a clear break above, only the closest line is surely the title: the others may be text of the job above.
        sure = first == 0 or not self.lines[first - 1][0].strip() or self.lines[first - 1][0].rstrip()[-1] in ".;"
        if first == 0:
            self.title_size = len(above)
        elif not sure and self.title_size:
            above = above[: self.title_size]
            title = self._joined_title(above)
        entry = self._open(title, period)
        for position in above:
            self.lines[position] = (self.lines[position][0], entry if sure or position == above[0] else None)
        self.lines.append((line, entry))


def parse_cv(text: str, *, today: date | None = None, file: CvFile | None = None) -> ParsedCV:
    """Split resume text into sections and entries, leaving empty whatever is not clear."""
    today = today or date.today()
    lines: list[CvLine] = []
    entries: list[CvEntry] = []
    heading: _Heading | None = None
    reader = _EntryReader(UNSCOPED, False, today, entries)

    def close() -> None:
        lines.extend(
            CvLine(line.strip(), reader.section, owner, reader.mixed) for line, owner in reader.lines if line.strip()
        )

    for line in _joined_lines(text):
        found = _heading(line)
        if found and not _inside_job(found, heading):
            close()
            heading = found
            reader = _EntryReader(found.section, found.mixed, today, entries)
        else:
            reader.add(line)
    close()
    return ParsedCV(file or CvFile("txt", len(text.encode()), text, (text,)), tuple(lines), tuple(entries))


def read_cv(path: Path, *, today: date | None = None) -> ParsedCV:
    """Read a resume file and its career sections."""
    file = read_cv_file(path)
    return parse_cv(file.text, today=today, file=file)


# --- Skills -----------------------------------------------------------------------------------

_LEVEL_WORDS = {
    "initial": r"basic[oa]s?|nocoes|iniciante|introdutori[oa]|familiaridade|basic|beginner",
    "practical": r"intermediari[oa]s?|vivencia|intermediate",
    "strong": r"avancad[oa]s?|dominio|proficien(?:te|cia|cy|t)|solid[oa]s?|especialista|advanced|expert",
}
_LEVEL = "|".join(f"(?P<{name}>{words})" for name, words in _LEVEL_WORDS.items())
_LEVEL_HEAD = re.compile(rf"\W*(?:nivel )?(?:{_LEVEL})\s*:")
_LEVEL_AFTER = re.compile(rf"\s*[:(\-]*\s*(?:nivel |conhecimento )?(?:{_LEVEL})\b")
_LEVEL_BEFORE = re.compile(
    rf"\b(?:{_LEVEL})(?: (?:conhecimentos?|experiencia|dominio|knowledge|experience|skills))? (?:em|de|com|in|of|with) $"
)


def _declared_level(line: str, names: list[str]) -> str:
    """Level written for a skill in this line, such as "Python (avançado)" or "noções de Docker"."""
    found = _LEVEL_HEAD.match(line)
    for name in names:
        if found:
            break
        at = re.search(rf"(?<!\w){re.escape(name)}(?!\w)", line)
        if at:
            found = _LEVEL_AFTER.match(line, at.end()) or _LEVEL_BEFORE.search(line[max(0, at.start() - 60) : at.start()])
    return found.lastgroup if found else ""


def skill_hits(text: str, pack: dict[str, Any], matcher: SkillMatcher) -> tuple[dict[str, int], dict[str, list[str]]]:
    """Count the pack skills named in ``text`` and return them with the known spellings of each group."""
    canonical_map: dict[str, str] = {}
    groups: dict[str, list[str]] = {}
    for group in pack.get("synonyms") or []:
        if not group:
            continue
        canonical = str(group[0]).strip()
        groups[canonical] = [str(term).strip() for term in group if str(term).strip()]
        for term in groups[canonical]:
            canonical_map[_fold(term)] = canonical
    scores: dict[str, int] = {}
    for word in resume_vocabulary(pack):
        canonical = canonical_map.get(_fold(word), word)
        hits = sum(matcher.count(text, variant) for variant in groups.get(canonical, [word]))
        if hits > 0:
            scores[canonical] = max(scores.get(canonical, 0), hits)
    return scores, groups


def _snippet(line: str, holds_skill: Any) -> str:
    line = _BOLD.sub(r"\1", line)
    if len(line) <= SNIPPET_CHARS:
        return line
    for start in range(0, len(line), SNIPPET_CHARS // 2):
        piece = _whole_words(line, start)
        if holds_skill(piece):
            return piece
    return _whole_words(line, 0)


def _whole_words(line: str, start: int) -> str:
    """Cut a piece of the line between words and show with "…" where the text goes on."""
    end = start + SNIPPET_CHARS - 2  # Room for both marks.
    piece = line[start:end]
    if start and not line[start - 1].isspace():
        piece = piece.partition(" ")[2] or piece
    if end < len(line) and not line[end].isspace():
        piece = piece.rpartition(" ")[0] or piece
    return ("…" if start else "") + piece.strip() + ("…" if end < len(line) else "")


def skill_mentions(cv: ParsedCV, pack: dict[str, Any]) -> list[SkillMention]:
    """Tie each skill named in the resume to where it appears; a skill is never dropped for lack of a place."""
    text = cv.file.text
    matcher = SkillMatcher(pack)
    scores, groups = skill_hits(_fold(text), pack, matcher)
    variants = {skill: groups.get(skill, [skill]) for skill in scores}
    known = {_fold(skill) for skill in variants}
    transversal = [skill for skill in detect_cv_transversal_skills(text) if _fold(skill) not in known]
    flat_lines = [_flat(line.text) for line in cv.lines]
    mentions: list[SkillMention] = []

    def add(skill: str, names: list[str], holds_skill: Any) -> None:
        found = False
        for line, flat in zip(cv.lines, flat_lines, strict=True):
            if not holds_skill(line.text):
                continue
            entry = cv.entries[line.entry] if line.entry is not None else None
            # Under a shared heading, only a dated or titled job proves work.
            section = entry.section if entry else "projects" if line.mixed else line.section
            mentions.append(
                SkillMention(skill, section, entry, _declared_level(flat, names), _snippet(line.text, holds_skill))
            )
            found = True
        if not found:
            mentions.append(SkillMention(skill, ""))

    for skill, spellings in variants.items():
        names = sorted({_flat(name) for name in spellings}, key=len, reverse=True)

        def named(piece: str, names: list[str] = names, spellings: list[str] = spellings) -> bool:
            flat = _flat(piece)
            return any(name in flat for name in names) and any(matcher.count(piece, name) for name in spellings)

        add(skill, names, named)
    for skill in transversal:
        add(skill, [_flat(skill)], lambda piece, skill=skill: skill in detect_cv_transversal_skills(piece))
    return mentions


def _fold(text: str) -> str:
    folded = unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode("ascii")
    return " ".join(folded.lower().split())
