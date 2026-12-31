"""The count behind the website example must not publish partial or unrelated data."""
from __future__ import annotations

import importlib.util
import io
import urllib.error
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def terms(monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    spec = importlib.util.spec_from_file_location("site_terms", ROOT / "scripts" / "site_terms.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module.time, "sleep", lambda _seconds: None)
    return module


def _job(number: int, name: str, description: str = "") -> dict:
    return {"id": number, "name": name, "description": description}


@pytest.mark.parametrize("body", [b"<html>blocked</html>", b'{"message": "error"}', b"[]"])
def test_an_unexpected_answer_stops_the_count(terms: ModuleType, monkeypatch: pytest.MonkeyPatch, body: bytes) -> None:
    monkeypatch.setattr(terms.urllib.request, "urlopen", lambda *_args, **_kwargs: io.BytesIO(body))
    with pytest.raises(RuntimeError, match="devops"):
        terms.search("devops")


def test_a_failed_search_keeps_the_published_page(terms: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    def refuse(*_args: object, **_kwargs: object) -> None:
        raise urllib.error.HTTPError("https://example.com", 429, "Too Many Requests", None, None)  # type: ignore[arg-type]

    (tmp_path / "site").mkdir()
    (tmp_path / "docs").mkdir()
    (tmp_path / "site" / "areas.js").write_text('export const AREAS = {"Infra": {"DevOps": ["AWS"]}};\n', encoding="utf-8")
    page = tmp_path / "docs" / "TERMOS_DO_SITE.md"
    page.write_text("published", encoding="utf-8")
    monkeypatch.setattr(terms, "ROOT", tmp_path)
    monkeypatch.setattr(terms.urllib.request, "urlopen", refuse)
    monkeypatch.setattr("sys.argv", ["site_terms.py"])
    with pytest.raises(RuntimeError):
        terms.main()
    assert page.read_text(encoding="utf-8") == "published"


def test_an_empty_search_is_a_valid_answer(terms: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(terms.urllib.request, "urlopen", lambda *_args, **_kwargs: io.BytesIO(b'{"data": []}'))
    assert terms.search("sysadmin") == []


def test_network_jobs_leave_out_social_media_and_field_work(terms: ModuleType) -> None:
    names = [
        "Analista de Redes Pleno", "ANALISTA REDES JR", "Analista de Redes Sociais", "Encanador Redes Água I",
        "Formação de Eletricistas de Redes",
    ]
    jobs = [_job(number, name) for number, name in enumerate(names)]
    found = {query: jobs for query in terms.SEARCHES["Redes"]}
    assert set(terms.matching_jobs("Redes", found)) == {"0", "1"}


def test_escaped_signs_do_not_erase_the_text_between_them(terms: ModuleType) -> None:
    text = "<p>Tempo &lt; 2 anos</p><p>Kubernetes</p><p>SLA &gt; 99%</p>"
    jobs = terms.matching_jobs("DevOps", {"devops": [_job(1, "DevOps", text)]})
    assert "kubernetes" in jobs["1"] and "<p>" not in jobs["1"]


def test_no_jobs_shows_no_count(terms: ModuleType) -> None:
    assert terms.shares({"AWS": 0}, 0) == "sem vagas"
