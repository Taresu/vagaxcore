"""Tests for the resume rule catalog, the three audit states, and the guide page."""
from __future__ import annotations

import html
import io
from datetime import date
from pathlib import Path

import pytest

from vagaxcore.core.config import load_pack
from vagaxcore.onboarding.cv_parser import audit_cv_readability
from vagaxcore.onboarding.cv_rules import load_cv_rules, parse_cv_rules, rule_by_id
from vagaxcore.web.server import create_app


def test_catalog_is_complete_and_unique() -> None:
    rules = load_cv_rules()
    assert len({r.id for r in rules}) == len(rules) == 13
    for rule in rules:
        assert rule.state in {"fix", "review", "self_check"}
        assert rule.section in {"include", "remove", "results", "before_sending"}
        assert rule.title and rule.reason and rule.action
        assert (rule.source is None) == (rule.evidence == "ours")
        if rule.source:
            assert rule.source.url.startswith("https://") and rule.source.name
            date.fromisoformat(rule.source.read_on)


def test_catalog_copy_makes_no_promise() -> None:
    text = " ".join(f"{r.title} {r.reason} {r.action}" for r in load_cv_rules()).lower()
    for banned in ("pronto para envio", "garant", "7 segundos", "dado sensível", "dados sensíveis"):
        assert banned not in text


def test_rule_by_id() -> None:
    assert rule_by_id("contact_email").state == "fix"
    with pytest.raises(KeyError):
        rule_by_id("missing")


_VALID = {
    "id": "x", "state": "review", "section": "include", "automated": False, "title": "T",
    "reason": "R", "action": "A", "evidence": "ours", "source": None,
}


@pytest.mark.parametrize(
    ("change", "field"),
    [
        ({"state": "blocker"}, "state"),
        ({"section": "other"}, "section"),
        ({"title": " "}, "title"),
        ({"automated": "yes"}, "automated"),
        ({"evidence": "official"}, "source"),
        ({"evidence": "official", "source": {"name": "N", "url": "http://x", "read_on": "2026-12-30"}}, "source"),
    ],
)
def test_invalid_rule_is_rejected(change: dict, field: str) -> None:
    assert len(parse_cv_rules([_VALID])) == 1
    with pytest.raises(ValueError, match=field):
        parse_cv_rules([{**_VALID, **change}])


def test_repeated_id_is_rejected() -> None:
    with pytest.raises(ValueError, match="id"):
        parse_cv_rules([_VALID, _VALID])


def _checks(text: str, file_format: str = "", pack: str = "tech-br") -> dict[str, dict]:
    audit = audit_cv_readability(text, pack=load_pack(pack), file_format=file_format)
    return {c["key"]: c for c in audit["checks"]}


def _states(text: str) -> dict[str, str]:
    return {key: check["state"] for key, check in _checks(text).items()}


def test_states_come_from_the_catalog() -> None:
    states = _states("Currículo curto")
    assert states["text_extraction"] == "review"
    assert states["contact_email"] == "fix"
    assert states["sections"] == "review"


def test_missing_linkedin_is_only_a_review() -> None:
    states = _states("Ana Exemplo ana@example.com")
    assert states["contact_email"] == "ok"
    assert states["contact_links"] == "review"


def test_a_work_link_without_email_is_still_a_fix() -> None:
    states = _states("Ana Exemplo github.com/ana")
    assert states["contact_email"] == "fix"
    assert states["contact_links"] == "ok"


def test_every_check_is_an_automated_rule_with_reason_and_action() -> None:
    checks = audit_cv_readability("Currículo curto", pack=load_pack("tech-br"))["checks"]
    assert {c["key"] for c in checks} == {r.id for r in load_cv_rules() if r.automated}
    for check in checks:
        rule = rule_by_id(check["key"])
        assert (check["reason"], check["action"]) == (rule.reason, rule.action)
        assert check["source"] == ({"name": rule.source.name, "url": rule.source.url} if rule.source else None)


def test_audit_has_no_counter_and_lists_self_checks() -> None:
    audit = audit_cv_readability("Currículo curto", pack=load_pack("tech-br"))
    assert not {"ok_count", "total_count"} & set(audit)
    assert len(audit["self_checks"]) == 4
    assert all(item["label"] and item["action"] for item in audit["self_checks"])


def test_unrecognized_resume_still_returns_the_audit(tmp_path: Path) -> None:
    client = create_app(tmp_path, include_entry_points=False).test_client()
    resp = client.post(
        "/api/setup/parse-cv",
        data={"pack": "tech-br", "cv": (io.BytesIO(b"Texto sem habilidades"), "cv.txt")},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 400
    assert resp.get_json()["audit"]["checks"]


def test_setup_page_uses_the_three_states(tmp_path: Path) -> None:
    client = create_app(tmp_path, include_entry_points=False).test_client()
    page = client.get("/configurar").get_data(as_text=True)
    for label in ("Corrigir", "Vale revisar", "Confira você", "Sugestão nossa"):
        assert label in page
    assert "ok_count" not in page and "total_count" not in page


def test_guide_shows_every_rule_before_setup(tmp_path: Path) -> None:
    client = create_app(tmp_path, include_entry_points=False).test_client()
    resp = client.get("/guia-curriculo")
    page = html.unescape(resp.get_data(as_text=True))
    assert resp.status_code == 200
    for heading in ("O que incluir", "O que tirar", "Como mostrar resultados", "Antes de enviar"):
        assert heading in page
    for rule in load_cv_rules():
        assert rule.title in page and rule.reason in page and rule.action in page
        assert rule.source is None or rule.source.url in page
    assert "Sugestão nossa" in page


def test_setup_links_to_the_guide(tmp_path: Path) -> None:
    client = create_app(tmp_path, include_entry_points=False).test_client()
    assert 'href="/guia-curriculo"' in client.get("/configurar").get_data(as_text=True)


def test_guide_example_is_recognized_as_a_result(tmp_path: Path) -> None:
    example = "o tempo de geração caiu de 40 para 15 minutos"
    client = create_app(tmp_path, include_entry_points=False).test_client()
    assert example in client.get("/guia-curriculo").get_data(as_text=True)
    assert _states(example)["concrete_evidence"] == "ok"


@pytest.mark.parametrize("text", [
    "Atendi 120 chamados por semana",
    "Economizei R$ 50.000 por ano",
    "Treinei 15 pessoas",
    "Reduzi o tempo de 3 horas para 20 minutos",
    "Os erros caíram de 40 para 15",
    "Served 200 users and 12 clients",
    "3 years of experience",
    "3 anos de experiência",
    "Handled 50 tickets per day",
    "Reduzi em 30% o custo",
])
def test_quantities_are_recognized(text: str) -> None:
    assert _states(text)["concrete_evidence"] == "ok"


@pytest.mark.parametrize("text", [
    "Responsável por atividades diversas. Tenho 28 anos.",
    "Solteira, 28 anos",
    "28 anos de idade",
    "Empresa Exemplo, de 2019 a 2021",
    "Python 3 e HTML5",
])
def test_age_dates_and_versions_are_not_results(text: str) -> None:
    assert _states(text)["concrete_evidence"] == "review"


def test_short_readable_resume_is_not_called_an_image() -> None:
    short = "Ana Exemplo ana@example.com Experiência Estágio em suporte Formação Computação Habilidades Python"
    check = _checks(short, ".pdf")["text_extraction"]
    assert check["state"] == "review"
    assert check["detail"].startswith("Lemos só 11 palavras")
    assert check["action"].startswith("Se nem todo o texto pode ser selecionado")
    assert _checks(short, ".txt")["text_extraction"]["state"] == "ok"
    assert _checks(short, ".md")["text_extraction"]["state"] == "ok"


def test_personal_site_is_not_denied() -> None:
    detail = _checks("Ana Souza ana@example.com anasouza.com.br", pack="design-br")["contact_links"]["detail"]
    assert "Não encontramos" not in detail
    assert "site próprio" in detail


def test_copy_matches_what_the_sources_say() -> None:
    assert "pesquisas" not in rule_by_id("length").reason
    assert rule_by_id("personal_data").action.startswith("Mantenha só cidade e estado.")
    email = rule_by_id("contact_email")
    assert email.source is not None and "Greenhouse" in email.source.name and "Greenhouse" in email.reason
