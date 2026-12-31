"""Career layer of the resume reader: sections, periods and skills in context."""
from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
from cv_samples import pdf_bytes

from vagaxcore.core.config import load_pack
from vagaxcore.onboarding.cv_parser import match_cv_against_pack
from vagaxcore.onboarding.parsed_cv import CvDate, ParsedCV, months_in, parse_cv, read_cv, skill_mentions

TODAY = date(2026, 6, 15)
REPO_ROOT = Path(__file__).resolve().parents[1]


def cv(text: str) -> ParsedCV:
    return parse_cv(text, today=TODAY)


def sections(text: str) -> dict[str, str]:
    return cv(text).sections


def periods(text: str) -> list[tuple[str, CvDate | None, CvDate | None, bool]]:
    return [(e.title, e.start, e.end, e.current) for e in cv(text).entries]


# --- Sections -------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("heading", "section"),
    [
        ("Experiência", "experience"),
        ("EXPERIÊNCIA PROFISSIONAL:", "experience"),
        ("## Experiência e projetos", "experience"),
        ("Histórico profissional", "experience"),
        ("Work Experience", "experience"),
        ("Trabalho voluntário", "experience"),
        ("**Projetos pessoais**", "projects"),
        ("Personal projects", "projects"),
        ("Competências técnicas", "skills"),
        ("Hard Skills", "skills"),
        ("Tecnologias e ferramentas", "skills"),
        ("Formação acadêmica", "education"),
        ("EDUCATION", "education"),
        ("Cursos e certificações", "certifications"),
        ("Licenses & Certifications", "certifications"),
        ("Idiomas", "other"),
        ("Resumo profissional", "other"),
    ],
)
def test_headings(heading: str, section: str) -> None:
    assert sections(f"Ana Exemplo\n{heading}\nconteúdo da parte") == {
        "unscoped": "Ana Exemplo", section: "conteúdo da parte",
    }


@pytest.mark.parametrize(
    "line",
    [
        "Experiência com Python e Docker.",
        "Experiência: 3 anos com Python",
        "- Experiência",
        "Projetos de dados para o varejo",
        "Tenho formação em computação",
    ],
)
def test_prose_never_opens_a_section(line: str) -> None:
    assert set(sections(f"Ana Exemplo\n{line}\nPython")) == {"unscoped"}


def test_projects_inside_a_job_and_as_a_real_section() -> None:
    job = "Experiência\nDev, Acme (2022 - 2024)\n{}\nMigrei para Docker\n"
    for inner in ("Projetos: migração de dados", "- Projetos", "    Projetos", "• Projetos"):
        assert set(sections(job.format(inner))) == {"experience"}
    assert sections(job.format("- Python") + "Projetos\nBot em Go")["projects"] == "Bot em Go"
    nested = "## Experiência\n### Dev (2022 - 2024)\n#### Projetos\nDocker\n## Projetos\nGo"
    assert "Docker" in sections(nested)["experience"] and sections(nested)["projects"] == "Go"


# --- Periods --------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "start", "end", "current"),
    [
        ("jan/2024 - mar/2025", CvDate(2024, 1), CvDate(2025, 3), False),
        ("01/2024 – 03/2025", CvDate(2024, 1), CvDate(2025, 3), False),
        ("janeiro de 2024 até março de 2025", CvDate(2024, 1), CvDate(2025, 3), False),
        ("Jan 2024 — Present", CvDate(2024, 1), None, True),
        ("jan. 2024 a atual", CvDate(2024, 1), None, True),
        ("desde 02/2024", CvDate(2024, 2), None, True),
        ("2023 - 2024", CvDate(2023), CvDate(2024), False),
        ("2024", CvDate(2024), CvDate(2024), False),
        ("01/03/2024 a 30/09/2024", CvDate(2024, 3), CvDate(2024, 9), False),
        # Unreadable, inverted or fully future dates stay empty.
        ("13/2024 - 05/2025", None, None, False),
        ("2025 - 2023", None, None, False),
        ("06/2027 - 12/2027", None, None, False),
        # Ongoing with a planned end: the start is kept.
        ("02/2023 - 12/2027", CvDate(2023, 2), None, True),
    ],
)
def test_periods(text: str, start: CvDate | None, end: CvDate | None, current: bool) -> None:
    assert periods(f"Experiência\nDev, Acme | {text}\n- Python") == [("Dev, Acme", start, end, current)]


@pytest.mark.parametrize(
    "lines",
    [
        "Dev Backend\nAcme\njan/2023 - atual\n- Python\nDev Júnior\n2021 - 2022\n- PHP",
        "jan/2023 - atual\nDev Backend\nAcme\n- Python\n2021 - 2022\nDev Júnior\n- PHP",
        "Dev Backend\nAcme\njan/2023 –\natual\n- Python\nDev Júnior\n2021\n– 2022\n- PHP",
    ],
)
def test_title_and_dates_on_separate_lines(lines: str) -> None:
    parsed = cv(f"Experiência\n{lines}")
    assert [(e.title.split(" / ")[0], e.start) for e in parsed.entries] == [
        ("Dev Backend", CvDate(2023, 1)), ("Dev Júnior", CvDate(2021)),
    ]
    by_skill = {m.skill: m.entry for m in skill_mentions(parsed, load_pack("tech-br"))}
    assert by_skill["python"] == parsed.entries[0] and by_skill["php"] == parsed.entries[1]


def test_dates_in_a_sentence_do_not_start_a_job() -> None:
    text = "Experiência\nDev, Acme (2022 - 2024)\n- Migrei o sistema de 2022 a 2023\nReduzi custos em 2023 com Docker."
    assert len(periods(text)) == 1


# --- Months ---------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("jobs", "months"),
    [
        (["jan/2024 - mar/2024"], 3),
        (["jan/2024 - jun/2024", "abr/2024 - set/2024"], 9),
        (["jan/2026 - atual"], 6),
        (["02/2026 - 12/2027"], 5),
        (["2023 - 2024"], 12),
        (["2024"], 6),
        (["2026 - atual"], 1),
        (["13/2024 - 05/2025"], 0),
    ],
)
def test_months_in(jobs: list[str], months: int) -> None:
    text = "Experiência\n" + "\n".join(f"Dev | {job}\n- Python" for job in jobs)
    assert months_in(cv(text).entries, TODAY) == months


def test_study_years_are_not_work_months() -> None:
    entries = cv("Formação\nSistemas, UTFPR | 02/2020 - 12/2023\nExperiência\nDev | jan/2024 - fev/2024").entries
    assert months_in(entries, TODAY) == 2
    assert months_in(entries, TODAY, section="education") == 47


# --- Skills ---------------------------------------------------------------------------------


def test_skill_context_and_declared_level() -> None:
    parsed = cv(
        "Ana Exemplo\nResumo\nTrabalho com Python.\n"
        "Experiência\nDev | jan/2024 - atual\n- APIs em Python e Docker\n"
        "Projetos\nCatálogo em React\n"
        "Habilidades\nPython (avançado), SQL intermediário e noções de Kubernetes\nBásico: Java, Linux"
    )
    found = {(m.skill, m.section): (m.declared_level, m.entry) for m in skill_mentions(parsed, load_pack("tech-br"))}
    job = parsed.entries[0]
    assert found["python", "experience"] == ("", job) and found["docker", "experience"] == ("", job)
    assert found["python", "other"] == ("", None)
    assert ("react", "projects") in found
    levels = {skill: level for (skill, section), (level, _) in found.items() if section == "skills"}
    assert levels == {
        "python": "strong", "sql": "practical", "kubernetes": "initial", "java": "initial", "linux": "initial",
    }


def test_mentions_name_the_same_skills_the_app_already_finds() -> None:
    for example, pack_name in (("tech-junior", "tech-br"), ("tech-seguranca", "tech-br"), ("design-ux-ui", "design-br")):
        pack = load_pack(pack_name)
        parsed = read_cv(REPO_ROOT / "examples" / example / "sample_cv.md", today=TODAY)
        assert {m.skill for m in skill_mentions(parsed, pack)} == set(match_cv_against_pack(parsed.file.text, pack)["skills"])


@pytest.mark.parametrize(
    ("line", "title"),
    [
        ("### Desenvolvedor - Projeto Exemplo (2023–2025)", "Desenvolvedor - Projeto Exemplo"),
        ("Desenvolvedor - Empresa [01/2023 - 12/2025]", "Desenvolvedor - Empresa"),
        ("Desenvolvedor (Freelancer) - 2023 - 2025", "Desenvolvedor (Freelancer)"),
        ("Desenvolvedor - Empresa (2023 - 2025) (Remoto)", "Desenvolvedor - Empresa (Remoto)"),
        ("Desenvolvedor (Remoto, 2023 - 2025)", "Desenvolvedor (Remoto)"),
    ],
)
def test_the_date_leaves_no_loose_bracket_in_the_title(line: str, title: str) -> None:
    assert [entry[0] for entry in periods(f"Experiência\n{line}\n- APIs em Python.")] == [title]


@pytest.mark.parametrize(
    ("dates", "start", "end"),
    [
        ("2023-2025", CvDate(2023), CvDate(2025)),
        ("2023–2025", CvDate(2023), CvDate(2025)),
        ("01/2023-12/2025", CvDate(2023, 1), CvDate(2025, 12)),
        ("jan/2023–12/2025", CvDate(2023, 1), CvDate(2025, 12)),
    ],
)
def test_a_period_needs_no_spaces_around_the_dash(dates: str, start: CvDate, end: CvDate) -> None:
    assert periods(f"Experiência\nDesenvolvedor - Empresa ({dates})\n- APIs em Python.") == [
        ("Desenvolvedor - Empresa", start, end, False)
    ]


@pytest.mark.parametrize("text", ["2023-05-10", "2023-05", "2023-20255"])
def test_other_numbers_with_a_dash_are_not_read_as_a_range_of_years(text: str) -> None:
    assert not [e for e in cv(f"Experiência\nDesenvolvedor | {text}\n- APIs.").entries if e.end and e.start != e.end]


def test_a_long_snippet_starts_and_ends_on_whole_words() -> None:
    line = "- " + "Construção cuidadosa de sistemas internos " * 6 + "com Docker " + "e manutenção de rotinas " * 8
    mention = next(m for m in skill_mentions(cv(f"Experiência\n{line}"), load_pack("tech-br")) if m.skill.lower() == "docker")
    assert "Docker" in mention.snippet and len(mention.snippet) <= 180
    assert set(mention.snippet.strip("…").split()) <= set(line.split())


def test_snippet_drops_markdown_emphasis_but_keeps_other_symbols() -> None:
    def snippet(line: str) -> str:
        return next(m.snippet for m in skill_mentions(cv(line), load_pack("tech-br")) if m.skill.lower() == "python")

    assert snippet("- **Linguagens:** Python, SQL").lstrip("- ") == "Linguagens: Python, SQL"
    assert "test_*.py" in snippet("Scripts em Python: test_*.py e __init__.py")
    assert "__init__.py" in snippet("Scripts em Python: test_*.py e __init__.py")


def test_snippet_is_short_and_contains_the_skill() -> None:
    parsed = cv("Experiência\nDev | 2024\n- " + "palavra " * 60 + "Docker " + "palavra " * 60)
    (mention,) = [m for m in skill_mentions(parsed, load_pack("tech-br")) if m.skill == "docker"]
    assert len(mention.snippet) <= 180 and "Docker" in mention.snippet


def test_two_column_pdf_does_not_give_sidebar_skills_to_a_job(tmp_path: Path) -> None:
    main = [(220, 700, "Experiência"), (220, 680, "Dev | jan/2024 - atual"), (220, 660, "- APIs em Python")]
    side = [(40, 700, "Habilidades"), (40, 680, "Kubernetes"), (40, 660, "Terraform")]
    by_row = [item for pair in zip(side, main, strict=True) for item in pair]
    for order in (side + main, main + side, by_row):
        path = tmp_path / "cv.pdf"
        path.write_bytes(pdf_bytes([order]))
        mentions = skill_mentions(read_cv(path, today=TODAY), load_pack("tech-br"))
        assert not [m for m in mentions if m.entry and m.skill in {"kubernetes", "terraform"}]


def test_repr_never_shows_resume_text() -> None:
    parsed = cv("segredo topo\nExperiência\nsegredo Dev | 2024\n- segredo Python")
    mentions = skill_mentions(parsed, load_pack("tech-br"))
    assert mentions and "segredo" not in f"{parsed!r} {parsed.entries!r} {mentions!r} {parsed}"


@pytest.mark.parametrize("text", ["", "a" * 200_000, "jan " * 40_000, "- " * 90_000, "2024 - " * 25_000])
def test_odd_text_is_read_without_error_or_delay(text: str) -> None:
    assert skill_mentions(cv("Experiência\n" + text), load_pack("tech-br")) is not None


def test_a_job_without_dates_does_not_inherit_the_job_above() -> None:
    parsed = cv("Experiência\nAnalista, Acme | 2024\n- Rotinas em Python.\nAnalista Júnior, Beta\n- Rotinas em PHP.")
    entries = {m.skill: m.entry for m in skill_mentions(parsed, load_pack("tech-br"))}
    assert entries == {"python": parsed.entries[0], "php": None}


def test_wrapped_list_text_stays_in_its_job() -> None:
    parsed = cv("Experiência\nDev, Acme | 2024\n- APIs usando\nPython e FastAPI\n- Rotinas com Docker")
    assert {m.entry for m in skill_mentions(parsed, load_pack("tech-br"))} == {parsed.entries[0]}


def test_labels_and_durations_are_not_job_titles() -> None:
    labels = (
        "Experiência\nEmpresa: Alfa\nCargo: Analista\nPeríodo: 03/2022 a 08/2024\nSuporte em Linux.\n"
        "Empresa: Gama\nCargo: Estagiário\nPeríodo: 01/2021 a 02/2022\nScripts em Python."
    )
    assert [e.title for e in cv(labels).entries] == ["Empresa: Alfa / Cargo: Analista", "Empresa: Gama / Cargo: Estagiário"]
    linkedin = "Experiência\nAlfa\n4 anos\nDev Pleno\njaneiro de 2024 - Present (3 anos)\nAPIs em Java"
    assert [e.title for e in cv(linkedin).entries] == ["Alfa / Dev Pleno"]
