"""Count how many public Gupy jobs cite each term of the website example, to show where they came from.

Reads site/areas.js, searches the public Gupy portal (no login) for each specialty, keeps the jobs whose
title matches the search, and writes docs/TERMOS_DO_SITE.md with the share of jobs that cite each term.

    uv run python scripts/site_terms.py
"""
from __future__ import annotations

import argparse
import html
import json
import re
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

from vagaxcore.scoring.fit_engine import _in_text, _norm

ROOT = Path(__file__).resolve().parents[1]
API = "https://portal.gupy.io/api/job-search/jobs"
HEADERS = {"User-Agent": "Mozilla/5.0", "Accept": "application/json", "Referer": "https://portal.gupy.io/"}

# The searches for each specialty of the example. A job counts when its title has one of them.
SEARCHES: dict[str, tuple[str, ...]] = {
    "Análise e BI": ("analista de dados", "business intelligence", "power bi"),
    "Engenharia": ("engenheiro de dados", "engenharia de dados"),
    "Ciência": ("cientista de dados", "ciência de dados"),
    "IA generativa": ("inteligência artificial", "ia generativa", "engenheiro de ia"),
    "MLOps": ("mlops", "machine learning"),
    "UX/UI": ("ux", "product designer", "ui designer"),
    "Gráfico": ("designer gráfico", "design gráfico"),
    "Marca": ("branding", "diretor de arte"),
    "Motion": ("motion", "editor de vídeo", "videomaker", "3d"),
    "Redes sociais": ("social media", "redes sociais"),
    "Pesquisa UX": ("ux", "product designer", "ui designer", "designer de produto"),
    "DevOps": ("devops",),
    "Cloud": ("cloud", "aws", "azure"),
    "SRE": ("sre", "site reliability"),
    "Redes": ("analista de redes", "analista redes"),
    "Linux": (
        "infraestrutura de ti", "analista de infraestrutura", "sysadmin", "dba", "administrador de banco de dados",
    ),
    "DevSecOps": ("devsecops",),
    "Backend": ("backend", "back-end", "desenvolvedor java", "desenvolvedor python", ".net"),
    "Frontend": ("frontend", "front-end", "react"),
    "Fullstack": ("fullstack", "full stack"),
    "Mobile": ("mobile", "android", "flutter", "ios"),
    "SAP": ("abap", "sap"),
    "Testes": ("qa", "quality assurance", "analista de testes"),
    "Automação": ("automação de testes", "qa automation", "sdet"),
    "AppSec": ("appsec", "segurança de aplicações", "application security"),
    "Blue Team": ("soc", "blue team", "resposta a incidentes", "cyber security"),
    "Red Team": ("pentest", "red team", "segurança ofensiva"),
    "GRC": ("grc", "governança de segurança", "privacidade"),
    "Identidade": ("iam", "gestão de acessos", "gestão de identidade"),
}
# Few jobs are named after user research, so these count UX jobs whose text also has one of the expressions.
ALSO_IN_TEXT: dict[str, tuple[str, ...]] = {
    "Pesquisa UX": (
        "pesquisa com usuários", "pesquisas com usuários", "pesquisa de usuários", "pesquisa ux", "ux research",
        "user research", "entrevistas com usuários", "testes de usabilidade", "service design", "design de serviços",
    ),
}

# Titles that have the words of the search but belong to another field.
NOT_IN_TITLE: dict[str, tuple[str, ...]] = {"Redes": ("redes sociais",)}
WEAK_SAMPLE = 15
NOTES = (
    "## Como ler",
    "",
    "- Os nomes são os dos botões do site. **Linux** reúne servidores, infraestrutura e banco de dados. "
    "**DevSecOps** aparece em duas áreas, com as mesmas vagas.",
    "- Só os seis termos do exemplo são contados, escritos como estão aqui. Sinônimos e outros termos ficam de fora.",
    "- Os termos do exemplo foram escolhidos na contagem de 22/12/2026. As vagas abertas mudam, e um deles pode aparecer com zero.",
    "- A mesma vaga achada em duas buscas conta uma vez. A mesma vaga publicada com códigos diferentes, "
    "em várias cidades por exemplo, conta mais de uma.",
    f"- Com menos de {WEAK_SAMPLE} vagas, a tabela mostra a contagem em vez da porcentagem, porque o sinal é fraco.",
    "",
    "## Limites",
    "",
    "- **A busca puxa o resultado.** Quando a tecnologia faz parte da busca, como react, aws, power bi, sap ou "
    "desenvolvedor java, a porcentagem dela sobe por isso. Não serve para comparar React com Vue, nem AWS com GCP.",
    "- É um retrato de um dia, só da Gupy, com no máximo 100 vagas por busca. Serve para mostrar o que aparece com "
    "frequência, não para medir o mercado.",
    "- Um termo citado não quer dizer que é obrigatório.",
    "",
)


def shares(counts: dict[str, int], total: int) -> str:
    """Terms from the most to the least cited; plain counts when the sample is weak."""
    if not total:
        return "sem vagas"
    ordered = sorted(counts.items(), key=lambda item: -item[1])
    if total < WEAK_SAMPLE:
        return ", ".join(f"{term} {count} de {total}" for term, count in ordered)
    return ", ".join(f"{term} {round(100 * count / total)}%" for term, count in ordered)


def site_areas() -> dict[str, dict[str, list[str]]]:
    source = (ROOT / "site" / "areas.js").read_text(encoding="utf-8")
    return json.loads(source.split("AREAS = ", 1)[1].rstrip().removesuffix(";"))


def search(query: str) -> list[dict]:
    """Jobs of one search. Stops the count when Gupy does not answer, so that a partial page is never published."""
    url = f"{API}?{urllib.parse.urlencode({'jobName': query, 'limit': 100, 'offset': 0})}"
    problem: Exception | None = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=20) as answer:  # noqa: S310
                payload = json.load(answer)
            if isinstance(payload, dict) and isinstance(payload.get("data"), list):
                return payload["data"]
            problem = ValueError("answer without a list of jobs")
        except (OSError, ValueError) as error:
            problem = error
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Gupy did not answer the search {query!r}: {problem}") from problem


def matching_jobs(specialty: str, found: dict[str, list[dict]]) -> dict[str, str]:
    """Text of each job whose title matches the specialty, by job id."""
    also = ALSO_IN_TEXT.get(specialty)
    jobs: dict[str, str] = {}
    for query in SEARCHES[specialty]:
        for job in found[query]:
            title = _norm(job.get("name"))
            if not _in_text(query, title) or any(_in_text(other, title) for other in NOT_IN_TITLE.get(specialty, ())):
                continue
            # Tags go first: an escaped "<" is text, not the start of a tag.
            description = html.unescape(re.sub(r"<[^>]+>", " ", job.get("description") or ""))
            text = _norm(f"{job.get('name')} {description}")
            if not also or any(_in_text(expression, text) for expression in also):
                jobs[str(job["id"])] = text
    return jobs


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    areas = site_areas()
    queries = sorted({query for specialties in areas.values() for name in specialties for query in SEARCHES[name]})
    with ThreadPoolExecutor(3) as pool:
        found = dict(zip(queries, pool.map(search, queries), strict=True))

    used: set[str] = set()
    lines = [
        "# De onde vêm os termos do exemplo do site",
        "",
        f"Contagem feita em {date.today():%d/%m/%Y} com `uv run python scripts/site_terms.py`, "
        "na busca pública do [portal da Gupy](https://portal.gupy.io/), sem login.",
        "",
        "Para cada especialidade, o script busca os nomes de cargo da coluna **Buscas**, lê até 100 vagas por busca "
        "e fica só com as que têm um desses nomes no título. Depois conta quantas citam cada termo, no título ou "
        "na descrição.",
        "",
        "Em **Pesquisa UX** quase não há vagas com esse cargo no título. Por isso a contagem usa as vagas de UX e produto "
        "cujo texto também cita pesquisa com usuários, testes de usabilidade ou design de serviços.",
        "",
        *NOTES,
    ]
    for area, specialties in areas.items():
        lines += [f"## {area}", "", "| Especialidade | Buscas | Vagas lidas | Quantas citam cada termo |", "| --- | --- | --- | --- |"]
        for specialty, terms in specialties.items():
            searches = SEARCHES[specialty]
            jobs = matching_jobs(specialty, found)
            used.update(jobs)
            total = len(jobs)
            counts = {term: sum(_in_text(term, text) for text in jobs.values()) for term in terms}
            lines.append(f"| {specialty} | {', '.join(searches)} | {total} | {shares(counts, total)} |")
        lines.append("")
    (ROOT / "docs" / "TERMOS_DO_SITE.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"docs/TERMOS_DO_SITE.md: {len(used)} vagas diferentes contadas, em {len(queries)} buscas.")


if __name__ == "__main__":
    main()
