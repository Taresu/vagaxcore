from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from vagaxcore import pipeline
from vagaxcore.core import areas
from vagaxcore.core.config import load_config

PACKS = Path(__file__).resolve().parents[1] / "packs"


def _area(pack: str, key: str) -> dict:
    data = yaml.safe_load((PACKS / f"{pack}.yml").read_text(encoding="utf-8"))
    return next(area for area in data["areas"] if area["key"] == key)


SECURITY = _area("tech-br", "security")
DESIGN = _area("design-br", "design")


@pytest.mark.parametrize(
    "title",
    [
        "Analista de Cyber Segurança Pleno",
        "Cyber Security Engineer",
        "Consultor(a) de Segurança Ofensiva",
        "ANALISTA DE REDES E SEGURANCA JUNIOR",
        "Analista de Vulnerabilidades",
        "Analista de Segurança",
        "Analista de Segurança da Informação e Segurança do Trabalho",
    ],
)
def test_security_titles_are_found(title: str) -> None:
    assert areas.title_evidence({"title": title}, SECURITY)


@pytest.mark.parametrize(
    "kind", ["do Trabalho", "Patrimonial", "Viária", "de Alimentos", "Alimentar", "Empresarial", "do Paciente"]
)
def test_other_kinds_of_safety_are_not_information_security(kind: str) -> None:
    job = {"title": f"Analista de Segurança {kind}", "description": f"Atuar como analista de segurança {kind.lower()}."}
    assert areas.area_evidence(job, SECURITY) == []
    assert areas.specialty_matches(job, SECURITY) == set()


@pytest.mark.parametrize("title", ["Mechanical Design Engineer", "Design Engineer - Propeller Shafts", "Designer de Interiores"])
def test_engineering_and_interior_design_are_not_digital_design(title: str) -> None:
    job = {"title": title, "description": "SolidWorks, AutoCAD and mechanical drawings."}
    assert areas.area_evidence(job, DESIGN) == []
    assert areas.specialty_matches(job, DESIGN) == set()


def test_design_engineer_counts_next_to_a_digital_term() -> None:
    job = {"title": "Design Engineer", "description": "Prototype in Figma and React."}
    assert areas.title_evidence(job, DESIGN)
    assert areas.specialty_matches(job, DESIGN) == {"ux_ui"}


@pytest.mark.parametrize(
    ("title", "specialty"),
    [("Editor de Vídeos", "motion_3d"), ("Editores de Vídeo", "motion_3d"), ("Designer de Produtos", "ux_ui"), ("UX Designer", "ux_ui")],
)
def test_plurals_match_the_same_specialty(title: str, specialty: str) -> None:
    assert areas.specialty_matches({"title": title}, DESIGN) == {specialty}


def test_plural_does_not_join_unrelated_words() -> None:
    assert areas._matches("Societário e Social", ["soc"]) == []
    assert areas._matches("Marketing de designação", ["design"]) == []


OTHER_PROFESSIONS = [
    "SDR - Desenvolvedor de Vendas", "Desenvolvedor(a) de Negócios", "Business Developer - Analista", "Sales Developer",
    "Desenvolvedora de Fornecedores", "Analista Programador de Escalas", "Programador de Produção Jr",
    "Programador(a) de Manutenção", "Operador e Programador CNC", "Analista de Dados Cadastrais", "Recepcionista",
    "Recepcionistas - Turno da Noite", "Auxiliar de Farmácia", "Atendente de Farmácia", "Vendedor(a)", "Desossador",
    "Açougueiro", "Auxiliar de Produção", "Auxiliar de Cozinha", "Operador de Empilhadeira",
]


def _kept(titles: list[str], config: dict) -> list[str]:
    # The worst case: a posting full of words from the area.
    text = "Empresa com times de DevOps, SRE, desenvolvedor backend, analista de dados, QA, SIEM, designer e UX."
    jobs = [{"id": str(n), "title": title, "description": text} for n, title in enumerate(titles)]
    return [job["title"] for job in pipeline.filter_jobs(jobs, config)]


@pytest.mark.parametrize("persona", ["tech-junior", "design-ux-ui"])
def test_other_professions_are_dropped_even_from_an_older_profile(persona: str) -> None:
    config = load_config(PACKS.parent / "examples" / persona, packs_dir=PACKS)
    # A profile created before areas existed, with its own copy of the older list.
    assert not areas.active_area(config)
    config["search"]["exclude_title_terms"] = ["recepcionista", "vendedor"]
    assert _kept(OTHER_PROFESSIONS, config) == []


def test_jobs_with_similar_words_are_kept() -> None:
    titles = [
        "Desenvolvedor de Sistemas de Vendas", "Desenvolvedor Python - Produção", "Business Central Developer",
        "Analista de Dados - Setor Farmacêutico", "Analista de Sistemas e Negócios",
    ]
    config = load_config(PACKS.parent / "examples" / "tech-junior", packs_dir=PACKS)
    assert _kept(titles, config) == titles


@pytest.mark.parametrize("area", ["data_ai", "cloud_infra", "programming", "qa", "security"])
def test_a_term_inside_another_word_never_brings_a_job(area: str) -> None:
    """A board answered "devops" with "Desossador"."""
    for title in ("DESOSSADOR", "Desossador - Unidade Providência/Minas"):
        job = {"title": title, "description": "Desossa de carnes no açougue. A empresa tem cultura DevOps."}
        assert areas.area_evidence(job, _area("tech-br", area)) == []


def test_infrastructure_and_networks_of_other_professions_are_dropped() -> None:
    config = load_config(PACKS.parent / "examples" / "tech-junior", packs_dir=PACKS)
    config["profile"]["selected_area"] = "cloud_infra"
    others = [
        "Analista de Redes Sociais Sênior | Cross Border", "Analista de Projetos Pleno | Infraestrutura Urbana (Eng Civil)",
        "Analista de Facilities/Infraestrutura - Ribeirão Preto", "Analista de Infraestrutura Predial",
    ]
    wanted = ["Analista de Redes Pleno", "Analista de Infraestrutura", "Analista de Redes e de Comunicação de Dados"]
    assert _kept([*others, *wanted], config) == wanted


def test_design_of_networks_shops_and_circuits_is_dropped() -> None:
    config = load_config(PACKS.parent / "examples" / "design-ux-ui", packs_dir=PACKS)
    config["profile"]["selected_area"] = "design"
    others = [
        "Analista de Network Design Pleno (Middle Mile) - São Paulo/SP", "Especialista - Network Solutions Designer",
        "Electrical Designer, Senior", "ANIMALE | Jovem Aprendiz Loja | RIO DESIGN BARRA",
        "Assistente Pessoal Executivo(a) & Social Media",
    ]
    wanted = ["Product Designer Pleno", "Designer Gráfico", "Jovem Aprendiz - Design", "Social Media"]
    assert _kept([*others, *wanted], config) == wanted
