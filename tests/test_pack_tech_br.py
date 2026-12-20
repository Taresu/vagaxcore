from __future__ import annotations

from pathlib import Path

from vagaxcore import pipeline
from vagaxcore.core.config import load_config, load_pack, validate_config

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_tech_br_pack_covers_all_eight_tracks() -> None:
    pack = load_pack("tech-br", packs_dir=REPO_ROOT / "packs")
    track_keys = {t["key"] for t in pack["tracks"]}
    expected = {"backend", "frontend", "fullstack", "mobile", "cloud_devops", "data_ai", "qa", "security"}
    assert expected.issubset(track_keys)
    assert pack["synonyms"]
    assert pack["search"]["exclude_title_terms"]
    assert pack["search_shortcuts"]

    exclusions = {t.lower() for t in pack["search"]["exclude_title_terms"]}
    for tech_term in ("desenvolvedor", "backend", "frontend", "python", "dados"):
        assert tech_term not in exclusions


def test_security_synonyms_are_distinct_and_non_it_safety_is_excluded() -> None:
    cfg = load_config(REPO_ROOT / "examples" / "tech-estagio", packs_dir=REPO_ROOT / "packs")
    canon = pipeline._synonym_canon(cfg)
    security_groups = {canon.get(term, term) for term in ("owasp", "pentest", "siem", "iam")}
    assert len(security_groups) == 4

    dropped: list[dict[str, object]] = []
    kept = pipeline.filter_jobs(
        [
            {"id": "1", "title": "Estágio em Segurança do Trabalho", "description": "NR-10 e EPIs"},
            {"id": "2", "title": "Analista de Segurança Patrimonial", "description": "CFTV e rondas"},
            {
                "id": "3",
                "title": "Estágio em Segurança da Informação (AppSec / SOC)",
                "description": "OWASP, SIEM, Linux e Python",
                "job_type": "vacancy_type_internship",
            },
        ],
        cfg,
        dropped=dropped,
    )
    assert [job["id"] for job in kept] == ["3"]
    assert {item["id"] for item in dropped} == {"1", "2"}
    assert all(item["reason"] == pipeline.DROP_OFF_TARGET for item in dropped)


def test_examples_validate_cleanly() -> None:
    jr = load_config(REPO_ROOT / "examples" / "tech-junior", packs_dir=REPO_ROOT / "packs")
    assert validate_config(jr) == []
    assert jr["search"]["exclude_internships"] is True
    assert jr["search"]["only_internships"] is False

    intern = load_config(REPO_ROOT / "examples" / "tech-estagio", packs_dir=REPO_ROOT / "packs")
    assert validate_config(intern) == []
    assert intern["search"]["only_internships"] is True
    assert intern["search"]["exclude_internships"] is False
    assert intern["sources"]["gupy"]["type_sweeps"] == ["vacancy_type_internship"]
