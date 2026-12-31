"""Where each skill was used, as read from the resume and confirmed by the person."""
from __future__ import annotations

import io
from datetime import date
from pathlib import Path

import pytest
import yaml

from vagaxcore import pipeline
from vagaxcore.core.config import load_config, load_pack
from vagaxcore.onboarding.cv_evidence import clean_evidence, skill_evidence
from vagaxcore.onboarding.parsed_cv import parse_cv
from vagaxcore.web.server import create_app

TODAY = date(2026, 6, 15)
CV = """Alex Silva

Habilidades
Python, Kafka, Docker (avançado), noções de AWS

Experiência
Desenvolvedor Backend - Empresa Um
01/2023 - 12/2025
- APIs em Python.

Desenvolvedor - Empresa Dois
06/2025 - 09/2025
- Rotinas em Python e Django.

Projetos
Catálogo
- Interface em React.
"""


def read(text: str = CV) -> dict[str, dict]:
    pack = load_pack("tech-br")
    return {row["skill"].lower(): row for row in skill_evidence(parse_cv(text, today=TODAY), pack, today=TODAY)}


def test_the_strongest_place_is_the_proof() -> None:
    rows = read()
    assert rows["python"]["proof"] == "experience"
    assert rows["react"]["proof"] == "project"
    assert rows["kafka"]["proof"] == "listed"
    assert rows["python"]["snippet"] == "APIs em Python."
    assert "Empresa Um" in rows["python"]["place"]


def test_overlapping_jobs_do_not_count_twice() -> None:
    row = read()["python"]
    assert (row["months"], row["last_year"]) == (36, 2025)
    assert (row["level"], row["level_source"]) == ("strong", "time")


def test_written_level_comes_before_time() -> None:
    rows = read()
    assert (rows["docker"]["level"], rows["docker"]["level_source"]) == ("strong", "written")
    assert rows["aws"]["level"] == "initial"
    assert read("Experiência\nDev - Um\n01/2020 - 12/2025\n- Noções de Python.\n")["python"]["level"] == "initial"


@pytest.mark.parametrize(
    ("period", "level"),
    [("01/2025 - 05/2025", "initial"), ("01/2025 - 06/2025", "practical"),
     ("01/2023 - 11/2024", "practical"), ("01/2023 - 12/2024", "strong")],
)
def test_time_limits(period: str, level: str) -> None:
    assert read(f"Experiência\nDev - Empresa\n{period}\n- Uso de Python.\n")["python"]["level"] == level


def test_no_period_and_no_level_stay_empty() -> None:
    row = read()["kafka"]
    assert (row["level"], row["level_source"], row["months"], row["last_year"]) == ("", "", 0, None)


def test_resume_without_sections_is_only_a_mention() -> None:
    row = read("Trabalho com Python todos os dias.")["python"]
    assert (row["proof"], row["place"]) == ("listed", "")


def test_clean_keeps_only_valid_rows_of_saved_skills() -> None:
    rows = clean_evidence(
        [
            {"skill": "PYTHON", "proof": "experience", "level": "strong", "level_source": "time", "months": 36,
             "last_year": 2025, "place": "Empresa", "snippet": "x" * 500, "source": "cv", "other": "no"},
            {"skill": "python", "proof": "listed"},
            {"skill": "removed", "proof": "experience"},
            {"skill": "kafka", "proof": "invented", "level": ["strong"], "months": "many", "last_year": True},
            "junk",
        ],
        ["Python", "Kafka"],
    )
    assert rows == [{"skill": "Python", "proof": "experience", "level": "strong", "level_source": "time",
                     "months": 36, "last_year": 2025, "place": "Empresa", "snippet": "x" * 180, "source": "cv"}]
    assert clean_evidence("junk", ["Python"]) == clean_evidence(None, ["Python"]) == []


def test_clean_keeps_what_the_person_told_even_when_blank() -> None:
    assert clean_evidence([{"skill": "Python", "proof": "", "source": "person"}], ["Python"])[0]["source"] == "person"


# --- Configurar -----------------------------------------------------------------------------


def client_for(tmp_path: Path):
    return create_app(tmp_path / "data", include_entry_points=False).test_client()


def save(client, **extra):
    payload = {"pack": "tech-br", "area": "programming", "target_levels": ["junior"], "city": "São Paulo",
               "state_code": "SP", "skills": ["python", "kafka"], **extra}
    return client.post("/api/setup", json=payload)


def saved(tmp_path: Path) -> list[dict]:
    return yaml.safe_load((tmp_path / "data" / "candidate_profile.yml").read_text(encoding="utf-8")).get("cv_evidence", [])


ROW = {"skill": "python", "proof": "experience", "level": "strong", "level_source": "time", "months": 36,
       "last_year": 2025, "place": "Empresa Um", "snippet": "APIs em Python.", "source": "cv"}


def test_upload_returns_the_evidence_of_every_skill(tmp_path: Path) -> None:
    for auto_pack in ("0", "1"):
        data = client_for(tmp_path).post(
            "/api/setup/parse-cv",
            data={"pack": "tech-br", "auto_pack": auto_pack, "cv": (io.BytesIO(CV.encode()), "cv.txt")},
            content_type="multipart/form-data",
        ).get_json()
        assert {row["skill"] for row in data["evidence"]} == set(data["skills"])
    assert not (tmp_path / "data" / "candidate_profile.yml").exists()


def test_saved_evidence_returns_to_the_screen_as_text(tmp_path: Path) -> None:
    client = client_for(tmp_path)
    attack = "</script><script>alert(1)</script>"
    assert save(client, evidence=[{**ROW, "snippet": attack}]).status_code == 200
    assert saved(tmp_path)[0]["snippet"] == attack
    page = client.get("/configurar").get_data(as_text=True)
    assert "Empresa Um" in page
    assert attack not in page


def test_old_requests_keep_the_evidence_and_removed_skills_lose_it(tmp_path: Path) -> None:
    client = client_for(tmp_path)
    save(client, evidence=[ROW, {**ROW, "skill": "kafka"}])
    save(client, skills=["python"])
    assert [row["skill"] for row in saved(tmp_path)] == ["python"]
    save(client, evidence=[])
    assert saved(tmp_path) == []


def test_evidence_does_not_change_the_score_yet(tmp_path: Path) -> None:
    client = client_for(tmp_path)
    job = {"title": "Desenvolvedor Python Júnior", "company": "X", "location": "São Paulo, SP",
           "description": "Requisitos: Python avançado e Kafka.", "url": "https://example.com/1"}
    scores = []
    for evidence in ([], [ROW]):
        save(client, evidence=evidence)
        scores.append(pipeline.score_all([dict(job)], load_config(tmp_path / "data"))[0])
    assert scores[0]["score"] > 0
    assert scores[0] == scores[1]


def test_profile_edited_by_hand_still_opens(tmp_path: Path) -> None:
    client = client_for(tmp_path)
    save(client)
    path = tmp_path / "data" / "candidate_profile.yml"
    profile = yaml.safe_load(path.read_text(encoding="utf-8"))
    path.write_text(yaml.safe_dump({**profile, "cv_evidence": {"python": "yes"}}), encoding="utf-8")
    assert client.get("/configurar").status_code == 200
    assert save(client).status_code == 200
