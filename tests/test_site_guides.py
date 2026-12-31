"""The guides of the website come from docs/ and every link in them must work."""
from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path
from types import ModuleType

import pytest

pytest.importorskip("markdown_it")
ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def guides() -> ModuleType:
    spec = importlib.util.spec_from_file_location("site_guides", ROOT / "scripts" / "site_guides.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["site_guides"] = module
    spec.loader.exec_module(module)
    return module


def test_the_published_guides_match_docs(guides: ModuleType) -> None:
    for path, content in guides.build().items():
        assert (ROOT / path).read_text(encoding="utf-8") == content, f"{path}: run scripts/site_guides.py"


def test_every_link_to_a_guide_reaches_its_section(guides: ModuleType) -> None:
    files = {path: text for path, text in guides.build().items() if path.startswith("site/guias/") and path.endswith(".html")}
    ids = {path.removeprefix("site/guias/").removesuffix("index.html"): set(re.findall(r'\sid="([^"]+)"', text)) for path, text in files.items()}
    home = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    links = [("", target) for target in re.findall(r'(?:\./|vagaxcore\.thales-salata\.dev/)guias/([^"\\]*)', home)]
    for path, text in files.items():
        here = path.removeprefix("site/guias/").removesuffix("index.html")
        links += [(path, here + target) for target in re.findall(r'href="(#[^"]+)"', text)]
        links += [(path, target) for target in re.findall(r'href="\.\./((?!\.\.)[a-z-]+/[^"]*)"', text) if here]
    texts = guides.build()["site/guias/textos.js"]
    links += [("textos.js", target) for target in re.findall(r'"url": "\./([^"]+)"', texts)]
    assert len(links) > 100
    for origin, target in links:
        page, _, anchor = target.partition("#")
        assert page in ids, (origin, target)
        assert not anchor or anchor in ids[page], (origin, target)


def test_every_guide_is_in_the_sitemap(guides: ModuleType) -> None:
    sitemap = (ROOT / "site" / "sitemap.xml").read_text(encoding="utf-8")
    llms = (ROOT / "site" / "llms.txt").read_text(encoding="utf-8")
    for slug in ["", *(f"{guide.slug}/" for guide in guides.GUIDES)]:
        assert f"<loc>{guides.SITE}guias/{slug}</loc>" in sitemap
        assert f"({guides.SITE}guias/{slug})" in llms


def test_a_link_to_a_missing_file_stops_the_build(guides: ModuleType) -> None:
    with pytest.raises(ValueError, match="does not exist"):
        guides.page_link("NAO_EXISTE.md", "ATS.md")
    assert guides.page_link("../README.md", "ATS.md") == f"{guides.GITHUB}README.md"
    assert guides.page_link("VAGAS_ABUSIVAS.md#2-o-que-a-lei-brasileira-diz", "ATS.md") == "../vaga-abusiva/#2-o-que-a-lei-brasileira-diz"


def test_markdown_cannot_add_html(guides: ModuleType) -> None:
    assert "<script" not in guides.render_body(guides.MARKDOWN.parse("<script>alert(1)</script>"))


def test_each_table_cell_carries_the_name_of_its_column(guides: ModuleType) -> None:
    """On a narrow screen each row becomes a block, and the header row is not visible."""
    body = guides.render_body(guides.MARKDOWN.parse("| Cargo | Faixa \"A\" |\n| --- | --- |\n| Dev | 10 |\n| QA | 8 |\n"))
    assert body.count('<td role="cell" data-label="Cargo">') == 2
    assert body.count('<td role="cell" data-label="Faixa &quot;A&quot;">') == 2
    assert '<table role="table">' in body and body.count('<tr role="row">') == 3


def test_the_roadmap_page_comes_from_docs_and_its_links_work(guides: ModuleType) -> None:
    page = guides.build()["site/roadmap/index.html"]
    assert f'<link rel="canonical" href="{guides.SITE}roadmap/">' in page
    for heading in ("Já saiu", "Próxima versão", "Depois", "Em estudo", "O que não vamos fazer"):
        assert re.search(rf"<h2 [^>]*>{heading}", page), heading
    ids = set(re.findall(r'\sid="([^"]+)"', page))
    assert set(re.findall(r'href="#([^"]+)"', page)) <= ids
    for target in re.findall(r'href="\.\./([^"#]*)', page):
        path = ROOT / "site" / target
        assert (path / "index.html" if path.is_dir() else path).exists(), target


def test_guides_and_roadmap_link_to_each_other(guides: ModuleType) -> None:
    assert guides.page_link("ATS.md#fontes", "ROADMAP.md") == "../guias/o-que-e-ats/#fontes"
    assert guides.page_link("ROADMAP.md", "ATS.md") == "../../roadmap/"


def test_the_roadmap_follows_the_published_version() -> None:
    """Publishing a version without moving its items to "Já saiu" must fail."""
    roadmap = (ROOT / "docs" / "ROADMAP.md").read_text(encoding="utf-8")
    project = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    current = re.search(r'^version = "([\d.]+)"', project, re.M)
    assert current
    number = lambda text: tuple(map(int, text.split(".")))  # noqa: E731
    published, planned = roadmap.split("\n## Próxima versão", 1)
    assert f"**{current[1]}**" in published
    coming = re.findall(r"^##+ .*?(\d+\.\d+\.\d+)", "## Próxima versão" + planned, re.M)
    assert coming and coming == sorted(coming, key=number)
    assert number(coming[0]) > number(current[1])


def test_the_roadmap_can_be_found(guides: ModuleType) -> None:
    read = lambda path: (ROOT / path).read_text(encoding="utf-8")  # noqa: E731
    url = f"{guides.SITE}roadmap/"
    assert f"<loc>{url}</loc>" in read("site/sitemap.xml")
    assert f"({url})" in read("site/llms.txt")
    assert '<a href="./roadmap/">Roadmap</a>' in read("site/index.html")
    for path, content in guides.build().items():
        if path.endswith(".html"):
            assert re.search(r'<a href="[./]+/roadmap/">Roadmap</a>', content), path
    assert f'href="{url}" target="_blank" rel="noopener noreferrer"' in read("src/vagaxcore/web/templates/configurar.html.j2")
    assert "(docs/ROADMAP.md)" in read("README.md") and "(docs/ROADMAP.md)" in read("README.en.md")
