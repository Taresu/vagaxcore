"""Fictional resumes for every area of both packs, clean and messy, with the expected reading."""
from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from cv_samples import docx_bytes, pdf_bytes, pdf_lines

# area: (role, skills of job 1, skills of job 2, skills of the project, skills only listed)
TECH = {
    "data_ai": ("Analista de Dados", ["Power BI", "SQL"], ["Python", "Airflow"], ["Pandas"], ["Tableau"]),
    "cloud_infra": ("Analista DevOps", ["Kubernetes", "Terraform"], ["Docker", "AWS"], ["Ansible"], ["Azure"]),
    "programming": ("Pessoa Desenvolvedora", ["Java", "Kafka"], ["PHP", "MySQL"], ["React"], ["Angular"]),
    "qa": ("Analista de QA", ["Cypress", "Postman"], ["Selenium", "Jira"], ["Playwright"], ["JMeter"]),
    "security": ("Analista de Segurança", ["Wazuh", "Splunk"], ["Nmap", "Burp Suite"], ["Metasploit"], ["Wireshark"]),
}
DESIGN = {
    "ux_ui": ("Designer de Produto", ["Figma", "Design System"], ["Adobe XD", "Wireframe"], ["Framer"], ["Miro"]),
    "graphic_visual": ("Designer Gráfico", ["Illustrator", "Photoshop"], ["InDesign", "Tipografia"], ["CorelDRAW"], ["Canva"]),
    "branding": ("Designer de Marca", ["Branding", "Illustrator"], ["Naming", "Photoshop"], ["Tipografia"], ["InDesign"]),
    "motion_3d": ("Motion Designer", ["After Effects", "Cinema 4D"], ["Premiere", "Blender"], ["DaVinci Resolve"], ["Photoshop"]),
    "social_content": ("Designer de Conteúdo", ["Canva", "Photoshop"], ["CapCut", "Illustrator"], ["Premiere"], ["Figma"]),
    "ux_research": ("Pesquisador UX", ["Teste de usabilidade", "Miro"], ["Personas", "Figma"], ["Service Design"], ["Notion"]),
}


@dataclass(frozen=True)
class Sample:
    pack: str
    area: str
    layout: str
    kind: str
    content: bytes
    by_job: dict[str, int]  # skill -> 0 or 1, the job where it was used
    elsewhere: tuple[str, ...]  # skills that no job proves
    months: int


def _layouts(role: str, one: list[str], two: list[str], project: str, listed: str) -> dict[str, tuple[list[str], int]]:
    a, b = one
    c, d = two
    tail = ["Formação", "Tecnologia, Faculdade Exemplo | 02/2018 - 12/2021"]
    return {
        "limpo": ([
            "Ana Exemplo", "ana@example.com", "Resumo", "Profissional da área.",
            "Experiência profissional",
            f"{role}, Acme | jan/2024 - dez/2024", f"- Uso diário de {a}.", f"- Rotinas com {b}.",
            f"{role} Júnior, Beta | jan/2023 - dez/2023", f"- Entregas com {c}.", f"- Apoio em {d}.",
            "Projetos", f"- Estudo com {project}.", "Habilidades", listed, *tail,
        ], 24),
        "caixa alta e linhas separadas": ([
            "ANA EXEMPLO", "EXPERIÊNCIA PROFISSIONAL:",
            role, "Acme", "01/2024 — 12/2024", f"• Uso diário de {a}", f"• Rotinas com {b}",
            f"{role} Júnior", "Beta", "01/2023 – 12/2023", f"• Entregas com {c}", f"• Apoio em {d}",
            "PROJETOS:", f"• Estudo com {project}", "HABILIDADES:", listed,
            "FORMAÇÃO ACADÊMICA:", *tail[1:],
        ], 24),
        "datas antes": ([
            "Ana Exemplo", "Experiência",
            "Jan 2024 até Dez 2024", role, "Acme", f"Uso diário de {a}.", f"Rotinas com {b}.",
            "Jan 2023 até Dez 2023", f"{role} Júnior", "Beta", f"Entregas com {c}.", f"Apoio em {d}.",
            "Competências", listed, "Projetos pessoais", f"Estudo com {project}.", *tail,
        ], 24),
        "data quebrada e sem marcador": ([
            "Ana Exemplo", listed, "Experiências", "",
            role, "janeiro de 2024 -", "dezembro de 2024", f"Uso diário de {a} e", f"rotinas com {b}", "",
            f"{role} Júnior", "janeiro de 2023", "- dezembro de 2023", f"Entregas com {c} e", f"apoio em {d}", "",
            "Projetos", f"Estudo com {project}", *tail,
        ], 24),
        "exportado do LinkedIn": ([
            "Contato", "ana@example.com", "Principais competências", listed, "Ana Exemplo", role,
            "Experiência", "Acme", role, "janeiro de 2024 - dezembro de 2024 (1 ano)", "São Paulo, Brasil",
            f"Uso diário de {a}", f"Rotinas com {b}",
            "Beta", f"{role} Júnior", "janeiro de 2023 - dezembro de 2023 (1 ano)", "São Paulo, Brasil",
            f"Entregas com {c}", f"Apoio em {d}", "Projetos", f"Estudo com {project}", *tail,
        ], 24),
        "datas estranhas": ([
            "Ana Exemplo", "Atuação profissional",
            f"{role} (2024 a 2024)", f"- Uso diário de {a}", f"- Rotinas com {b}",
            f"{role} Júnior (13/2023 - 12/2023)", f"- Entregas com {c}", f"- Apoio em {d}",
            "Projetos", f"- Estudo com {project}", "Ferramentas", listed, "Formação", "Tecnologia | 02/2025 - 12/2029",
        ], 6),
        "rótulos dentro do emprego": ([
            "Ana Exemplo", "Experiência",
            f"{role} - Acme - 01/2024 a 12/2024", "Projetos:", f"- Uso diário de {a}", "Tecnologias:", f"- {b}",
            f"{role} Júnior - Beta - 01/2023 a 12/2023", f"- Entregas com {c}", f"- Ferramentas: {d}",
            "Projetos", f"- Estudo com {project}", "Habilidades", listed, *tail,
        ], 24),
        "emprego sem data": ([
            "Ana Exemplo", "Experiência",
            f"{role}, Acme | jan/2024 - dez/2024", f"- Uso diário de {a}.", f"- Rotinas com {b}.",
            f"{role} Júnior, Beta", f"- Entregas com {c}.", f"- Apoio em {d}.",
            "Projetos", f"- Estudo com {project}.", "Habilidades", listed, *tail,
        ], 12),
    }


def _two_columns(lines: list[str], listed: str, *, by_row: bool) -> bytes:
    side = ["Habilidades", listed, "Idiomas", "Inglês"]
    left = [(40, 750 - 15 * row, text) for row, text in enumerate(side)]
    right = [(230, 750 - 15 * row, text) for row, text in enumerate(line for line in lines if line)]
    items = left + right
    if by_row:
        items.sort(key=lambda item: (-item[1], item[0]))
    return pdf_bytes([items])


def samples() -> Iterator[Sample]:
    for pack, areas in (("tech-br", TECH), ("design-br", DESIGN)):
        for area, (role, one, two, project, listed) in areas.items():
            by_job = dict.fromkeys(one, 0) | dict.fromkeys(two, 1)
            layouts = _layouts(role, one, two, project[0], listed[0])
            for layout, (lines, months) in layouts.items():
                for kind, build in (("pdf", pdf_lines), ("docx", docx_bytes)):
                    yield Sample(pack, area, layout, kind, build(lines), by_job, (*project, *listed), months)
            clean = [line for line in layouts["limpo"][0] if line not in ("Habilidades", listed[0])]
            for by_row in (False, True):
                name = "duas colunas, " + ("linha a linha" if by_row else "coluna a coluna")
                content = _two_columns(clean, listed[0], by_row=by_row)
                yield Sample(pack, area, name, "pdf", content, by_job, (*project, *listed), 24)
