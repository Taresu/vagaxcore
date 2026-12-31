"""Build the guides and the roadmap of the website from docs/, plus the text that the search of the guides reads.

The Markdown files in docs/ stay the only source. Run this after changing one of them:

    uv run python scripts/site_guides.py
"""
from __future__ import annotations

import argparse
import html
import json
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote

from markdown_it import MarkdownIt
from markdown_it.token import Token

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://vagaxcore.thales-salata.dev/"
GITHUB = "https://github.com/Taresu/vagaxcore/blob/main/"
OUTPUT = "site/guias"


@dataclass(frozen=True)
class Guide:
    source: str
    slug: str
    name: str
    description: str


GUIDES = (
    Guide("ATS.md", "o-que-e-ats", "O que é um ATS?",
          "O que o sistema de recrutamento faz, o que é mito, o que dizem os estudos e o que muda em cada plataforma."),
    Guide("VAGAS_ABUSIVAS.md", "vaga-abusiva", "Vaga abusiva, exigente ou ilegal?",
          "O que a lei brasileira diz sobre o anúncio, como medir o escopo da vaga e o que perguntar na entrevista."),
    Guide("VAGAS_POR_AREA.md", "vagas-por-area", "O que é justo pedir em cada área",
          "Tarefas normais e sinais de acúmulo em cada trilha de Tech e Design, com faixas de salário e as leis da área."),
    Guide("ALERTAS.md", "alertas", "Alertas de vagas",
          "O que cada aviso do VagaXcore significa, como as funções são contadas e onde ele erra."),
    Guide("DECISOES.md", "decisoes-tecnicas", "Decisões técnicas",
          "Por que os dados ficam no computador da pessoa, por que a nota segue regras fixas e o que cada escolha custa."),
    Guide("TERMOS_DO_SITE.md", "termos-das-vagas", "Termos mais citados nas vagas",
          "Quantas vagas públicas da Gupy citam cada termo do exemplo do site, por especialidade, e os limites da contagem."),
)
ROADMAP = Guide("ROADMAP.md", "roadmap", "Roadmap",
                "O que já saiu, o que vem na próxima versão do VagaXcore, o que está em estudo e o que não vamos fazer.")
BY_SOURCE = {guide.source: guide for guide in GUIDES}
MARKDOWN = MarkdownIt("commonmark", {"html": False}).enable("table")


def heading_id(text: str) -> str:
    """The anchor GitHub gives to a heading, without accents."""
    plain = "".join(char for char in unicodedata.normalize("NFKD", text) if not unicodedata.combining(char))
    return re.sub(r"[^\w\- ]", "", plain.lower()).strip().replace(" ", "-")


def plain_text(token: Token) -> str:
    return "".join(" " if child.type in ("softbreak", "hardbreak") else child.content for child in token.children or [])


def page_link(href: str, source: str) -> str:
    """Point to the page on the website when there is one, else to the file on GitHub."""
    if re.match(r"[a-z]+:", href):
        return href
    path, _, anchor = unquote(href).partition("#")
    anchor = f"#{heading_id(anchor)}" if anchor else ""
    if not path:
        return anchor
    if path == ROADMAP.source:
        return f"../../{ROADMAP.slug}/{anchor}"
    if path in BY_SOURCE:
        folder = "../guias/" if source == ROADMAP.source else "../"
        return f"{folder}{BY_SOURCE[path].slug}/{anchor}"
    target = (ROOT / "docs" / path).resolve()
    if not target.exists():
        raise ValueError(f"docs/{source}: {href} does not exist")
    return GITHUB + target.relative_to(ROOT).as_posix() + anchor


def parse(guide: Guide) -> tuple[str, list[Token], str | None]:
    """Title, body and English version of a guide."""
    tokens = MARKDOWN.parse((ROOT / "docs" / guide.source).read_text(encoding="utf-8"))
    if tokens[0].tag != "h1":
        raise ValueError(f"docs/{guide.source} must start with its title")
    title, tokens = plain_text(tokens[1]), tokens[3:]
    # The line with the other language and the README only makes sense on GitHub.
    if re.match(r"(English version|Read in English)", plain_text(tokens[1])):
        tokens = tokens[3:]
    english = guide.source.replace(".md", ".en.md")
    seen: Counter[str] = Counter()
    for index, token in enumerate(tokens):
        if token.type == "heading_open":
            anchor = heading_id(plain_text(tokens[index + 1]))
            repeated = seen[anchor]
            seen[anchor] += 1
            token.attrSet("id", f"{anchor}-{repeated}" if repeated else anchor)
        for child in token.children or []:
            if child.type == "link_open":
                child.attrSet("href", page_link(str(child.attrGet("href")), guide.source))
    return title, tokens, GITHUB + "docs/" + english if (ROOT / "docs" / english).exists() else None


TABLE_ROLES = {"table_open": "table", "thead_open": "rowgroup", "tbody_open": "rowgroup", "tr_open": "row", "th_open": "columnheader", "td_open": "cell"}


def label_tables(tokens: list[Token]) -> None:
    """Name the column in each cell: on a narrow screen the style turns each row into a block.

    The roles keep it a table for screen readers there.
    """
    headers: list[str] = []
    column = 0
    for index, token in enumerate(tokens):
        if token.type not in TABLE_ROLES:
            continue
        token.attrSet("role", TABLE_ROLES[token.type])
        if token.type == "table_open":
            headers = []
        elif token.type == "tr_open":
            column = 0
        elif token.type == "th_open":
            headers.append(plain_text(tokens[index + 1]))
        elif token.type == "td_open":
            token.attrSet("data-label", headers[column])
            column += 1


def render_body(tokens: list[Token]) -> str:
    label_tables(tokens)
    body = MARKDOWN.renderer.render(tokens, MARKDOWN.options, {})
    body = body.replace('<table role="table">', '<div class="guide-table">\n<table role="table">')
    body = body.replace("</table>", "</table>\n</div>")
    # The content policy of the website refuses inline styles, which column alignment would add.
    return re.sub(r' style="text-align:\w+"', "", body)


def sections(title: str, tokens: list[Token]) -> list[tuple[str, str, str, str]]:
    """Anchor, heading, heading above it and text of each section."""
    result: list[tuple[str, str, str, list[str]]] = [("", title, "", [])]
    above = ""
    for index, token in enumerate(tokens):
        if token.type == "heading_open":
            heading = plain_text(tokens[index + 1])
            result.append((str(token.attrGet("id")), heading, "" if token.tag == "h2" else above, []))
            if token.tag == "h2":
                above = heading
        elif token.type == "inline" and tokens[index - 1].type != "heading_open":
            result[-1][3].append(plain_text(token))
    return [(anchor, heading, parent, " ".join(" ".join(texts).split())) for anchor, heading, parent, texts in result if texts]


def shell() -> tuple[str, str]:
    """Header and footer of the page about the Fit, so that every page has the same ones."""
    page = (ROOT / "site" / "fit" / "index.html").read_text(encoding="utf-8")
    header = page[page.index('  <header class="top wrap">'):page.index("</header>") + len("</header>\n")]
    footer = page[page.index('  <footer class="wrap">'):page.index("</footer>") + len("</footer>\n")]
    return header, footer


def document(*, title: str, description: str, path: str, main: str, kind: str, script: str = "") -> str:
    up = "../" * path.count("/")
    header, footer = (part.replace('href="../', f'href="{up}') for part in shell())
    url = SITE + path
    data = {
        "@context": "https://schema.org",
        "@type": kind,
        "headline" if kind == "Article" else "name": title,
        "description": description,
        "url": url,
        "inLanguage": "pt-BR",
        "author": {"@type": "Person", "name": "Thales Salata", "url": "https://thales-salata.dev/"},
        "isPartOf": {"@type": "WebSite", "name": "VagaXcore", "url": SITE},
    }
    structured = json.dumps(data, ensure_ascii=False, indent=2).replace("<", "\\u003c")
    safe_title, safe_description = html.escape(title), html.escape(description)
    return f"""<!doctype html>
<!-- Built by scripts/site_guides.py. Edit the file in docs/ instead. -->
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{safe_title} | VagaXcore</title>
  <meta name="description" content="{safe_description}">
  <meta name="color-scheme" content="light dark">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="{"article" if kind == "Article" else "website"}">
  <meta property="og:locale" content="pt_BR">
  <meta property="og:site_name" content="VagaXcore">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{safe_title}">
  <meta property="og:description" content="{safe_description}">
  <meta property="og:image" content="{SITE}hoje.png">
  <meta property="og:image:width" content="1280">
  <meta property="og:image:height" content="820">
  <meta property="og:image:alt" content="Tela Hoje, com as vagas do dia ordenadas pelo Fit.">
  <meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">
{structured}
  </script>
  <link rel="icon" type="image/svg+xml" href="{up}favicon.svg">
  <link rel="preload" href="{up}fonts/space-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{up}fonts/plus-jakarta-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{up}styles.css">
  <script src="{up}theme.js" type="module"></script>
{script}</head>
<body>
  <a class="skip" href="#conteudo">Ir para o conteúdo</a>
{header}
  <main id="conteudo" class="doc">
{main}  </main>

{footer}</body>
</html>
"""


def guide_page(guide: Guide, title: str, tokens: list[Token], english: str | None) -> str:
    contents = "\n".join(
        f'          <li><a href="#{token.attrGet("id")}">{html.escape(plain_text(tokens[index + 1]))}</a></li>'
        for index, token in enumerate(tokens) if token.type == "heading_open" and token.tag == "h2"
    )
    other = f' · <a href="{english}" hreflang="en">Read in English</a>' if english else ""
    main = f"""    <article class="wrap guide">
      <p class="back-link"><a href="../">← Todos os guias</a></p>
      <h1>{html.escape(title)}</h1>
      <p class="byline">Por <a href="https://thales-salata.dev/">Thales Salata</a> · <a href="{GITHUB}docs/{guide.source}">Ver no GitHub</a>{other}</p>
      <details class="contents">
        <summary>Neste guia</summary>
        <ul>
{contents}
        </ul>
      </details>
{render_body(tokens)}    </article>
"""
    return document(title=title, description=guide.description, path=f"guias/{guide.slug}/", main=main, kind="Article")


def roadmap_page() -> str:
    title, tokens, _ = parse(ROADMAP)
    main = f"""    <article class="wrap guide">
      <h1>{html.escape(title)}</h1>
{render_body(tokens)}    </article>
"""
    return document(title=title, description=ROADMAP.description, path=f"{ROADMAP.slug}/", main=main, kind="WebPage")


def index_page() -> str:
    cards = "\n".join(
        f'        <li><a href="./{guide.slug}/">{html.escape(guide.name)}</a><p>{html.escape(guide.description)}</p></li>'
        for guide in GUIDES
    )
    main = f"""    <section class="wrap" aria-labelledby="titulo">
      <h1 id="titulo">Guias</h1>
      <p class="lead">Para entender os anúncios, os sistemas de recrutamento e o que o VagaXcore faz.</p>
      <form class="guide-search" id="busca" role="search">
        <label for="busca-campo">Buscar nos guias</label>
        <input type="search" id="busca-campo" placeholder="Ex.: plantão, estágio, Gupy" autocomplete="off" maxlength="100">
      </form>
      <noscript><p>A busca precisa de JavaScript. Os guias abaixo abrem sem ele.</p></noscript>
      <p class="small" id="busca-estado" role="status"></p>
      <ol class="guide-results" id="busca-resultados" hidden></ol>
      <ul class="guide-list" id="guias">
{cards}
      </ul>
    </section>
"""
    return document(
        title="Guias para ler vagas de Tech e Design",
        description="Guias sobre ATS, vagas abusivas, o que é justo pedir em cada área e como o VagaXcore funciona, com busca.",
        path="guias/", main=main, kind="CollectionPage", script='  <script src="./busca.js" type="module"></script>\n',
    )


def build() -> dict[str, str]:
    """Every generated file, by its path in the repository."""
    files = {f"{OUTPUT}/index.html": index_page(), f"site/{ROADMAP.slug}/index.html": roadmap_page()}
    searchable = []
    for guide in GUIDES:
        title, tokens, english = parse(guide)
        files[f"{OUTPUT}/{guide.slug}/index.html"] = guide_page(guide, title, tokens, english)
        searchable += [
            {
                "guide": f"{guide.name} · {parent}" if parent else guide.name,
                "url": f"./{guide.slug}/" + (f"#{anchor}" if anchor else ""), "heading": heading, "text": text,
            }
            for anchor, heading, parent, text in sections(title, tokens)
        ]
    rows = ",\n".join(json.dumps(row, ensure_ascii=False) for row in searchable)
    files[f"{OUTPUT}/textos.js"] = f"// Built by scripts/site_guides.py.\nexport const SECTIONS = [\n{rows}\n];\n"
    return files


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    for path, content in build().items():
        (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / path).write_text(content, encoding="utf-8", newline="\n")
        print(path)


if __name__ == "__main__":
    main()
