from __future__ import annotations

import base64
import json
import shutil
import subprocess
from datetime import UTC, datetime
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from vagaxcore.core.config import load_config
from vagaxcore.core.storage import write_json
from vagaxcore.pipeline import (
    _classify_track,
    _format_description,
    _truncate_summary,
    build_market_context,
    deduplicate,
    filter_jobs,
    group_multicity,
    render_static_pages,
    run_pipeline,
    score_all,
    select_today_jobs,
)

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_deduplicate_merges_same_gupy_posting_across_sources() -> None:
    jobs = [
        {
            "id": "gupy_555",
            "source": "Gupy",
            "title": "Desenvolvedor Backend Jr",
            "company": "Acme",
            "location": "São Paulo, SP",
            "modality": "remoto",
            "requisition_id": "555",
            "requisition_source": "Gupy",
            "url": "https://acme.gupy.io/job/555",
            "description": "Descrição completa com Python e FastAPI.",
        },
        {
            "id": "indeed_xyz",
            "source": "Indeed BR",
            "title": "Dev Backend Python",
            "company": "Acme",
            "location": "São Paulo",
            "modality": "",
            "apply_url": "https://acme.gupy.io/job/555",
            "description": "Curta.",
        },
    ]
    merged = deduplicate(jobs)
    assert len(merged) == 1
    assert merged[0]["modality"] == "remoto"
    assert "indeed_xyz" in merged[0]["also_ids"]


def test_filter_jobs_only_internships_and_exclude_internships() -> None:
    intern_cfg = load_config(REPO_ROOT / "examples" / "tech-estagio", packs_dir=REPO_ROOT / "packs")
    jr_cfg = load_config(REPO_ROOT / "examples" / "tech-junior", packs_dir=REPO_ROOT / "packs")

    batch = [
        {"id": "1", "title": "Estágio em Python", "description": "Bolsa-auxílio", "source": "Gupy"},
        {"id": "2", "title": "Desenvolvedor Python Júnior", "description": "CLT", "source": "Gupy"},
        {"id": "3", "title": "Motorista de Entrega", "description": "CNH B", "source": "Catho"},
    ]
    kept_intern = filter_jobs(batch, intern_cfg)
    assert [j["id"] for j in kept_intern] == ["1"]

    kept_jr = filter_jobs(batch, jr_cfg)
    assert [j["id"] for j in kept_jr] == ["2"]


def test_offline_rerender_pipeline_generates_all_outputs(tmp_path: Path) -> None:
    data_dir = tmp_path / "data"
    out_dir = data_dir / "output"
    out_dir.mkdir(parents=True)
    # Copy fictional junior config.
    (data_dir / "config.yml").write_text(
        (REPO_ROOT / "examples" / "tech-junior" / "config.yml").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    (data_dir / "candidate_profile.yml").write_text(
        (REPO_ROOT / "examples" / "tech-junior" / "candidate_profile.yml").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    write_json(
        out_dir / "jobs.json",
        [
            {
                "id": "gupy_101",
                "source": "Gupy",
                "title": "Desenvolvedor Backend Python Júnior",
                "company": "Acme",
                "location": "São Paulo, SP",
                "modality": "remoto",
                "url": "https://acme.gupy.io/job/101",
                "description": "Python, FastAPI, PostgreSQL, Docker, Git <script>alert(1)</script>",
                "posted_at": "2026-12-19",
            }
        ],
    )
    status = run_pipeline(data_dir, rerender=True, open_browser=False)
    assert status["kept"] == 1
    assert (out_dir / "hoje.html").exists()
    assert (out_dir / "vagas.html").exists()
    assert (out_dir / "mercado.html").exists()
    assert (out_dir / "source_health.json").exists()
    # Ensure raw script tag from job description was stripped/escaped (no XSS).
    vagas_html = (out_dir / "vagas.html").read_text(encoding="utf-8")
    assert "<script>alert(1)</script>" not in vagas_html


def test_deduplicate_merges_remote_jobs_when_one_source_has_empty_location() -> None:
    jobs = [
        {
            "id": "meuhome_1",
            "source": "MeuHome",
            "title": "Analista de Qualidade (QA/Tester) Pleno - Home Office",
            "company": "Ativa GR",
            "location": "Remoto",
            "modality": "remoto",
            "description": "Curta.",
        },
        {
            "id": "gupy_1",
            "source": "Gupy",
            "title": "Analista de Qualidade (QA/Tester) Pleno - Home Office",
            "company": "Ativa GR",
            "location": "",
            "modality": "remote",
            "description": "Descrição completa da vaga com Python, Pytest, Selenium e SQL.",
            "posted_at": "2026-12-16",
            "publication_evidence": {
                "value": "2026-12-16",
                "basis": "employer_publication",
                "confidence": "medium",
                "source": "Gupy API: publishedDate",
                "url": "https://ativagr.gupy.io/job/1",
            },
        },
    ]
    merged = deduplicate(jobs)
    assert len(merged) == 1
    assert merged[0]["posted_at"] == "2026-12-16"
    assert merged[0]["publication_evidence"]["confidence"] == "medium"
    assert "Python" in merged[0]["description"]


def test_score_all_demotes_talent_pool_below_open_roles() -> None:
    cfg = load_config(REPO_ROOT / "examples" / "tech-junior", packs_dir=REPO_ROOT / "packs")
    batch = [
        {
            "id": "pool_1",
            "source": "MeuHome",
            "title": "Banco de Talentos | Desenvolvedor Backend Python Júnior",
            "company": "Empresa Exemplo",
            "location": "São Paulo, SP",
            "modality": "remoto",
            "description": "Python, FastAPI, PostgreSQL, Docker, Git, Pytest, REST API.",
        },
        {
            "id": "open_1",
            "source": "Gupy",
            "title": "Desenvolvedor Backend Júnior",
            "company": "Outra Empresa",
            "location": "São Paulo, SP",
            "modality": "presencial",
            "description": "Python e SQL.",
        },
    ]
    scored = score_all(batch, cfg)
    assert [j["id"] for j in scored] == ["open_1", "pool_1"]
    assert scored[0]["talent_pool"] is False
    assert scored[1]["talent_pool"] is True


def test_classify_track_uses_word_boundaries_and_prioritizes_fullstack() -> None:
    cfg = load_config(REPO_ROOT / "examples" / "tech-junior", packs_dir=REPO_ROOT / "packs")
    backend_job = {
        "title": "Desenvolvedor Python Trainee",
        "description": "Ambiente colaborativo com Python, Flask, SQL, PostgreSQL e Git.",
    }
    assert _classify_track(backend_job, cfg) == "backend"

    fullstack_job = {
        "title": "Pessoa Desenvolvedora Fullstack Júnior (Python + React)",
        "description": "Atuação com Python, FastAPI, Django, APIs REST, PostgreSQL, React, TypeScript e Docker.",
    }
    assert _classify_track(fullstack_job, cfg) == "fullstack"


def test_format_description_single_pass_never_corrupts_mark_tags() -> None:
    raw = "Stack: Python, Docker Compose, Docker e <script>alert(1)</script>."
    html = _format_description(
        raw,
        covered=["Python", "Docker Compose"],
        gaps=["mark", "class", "hit", "Docker"],
    )
    assert "<script>" not in html
    assert "&lt;script&gt;" not in html
    assert '<mark class="hl-hit">Python<span class="sr-only"> (você tem)</span></mark>' in html
    assert '<mark class="hl-hit">Docker Compose<span class="sr-only"> (você tem)</span></mark>' in html
    assert '<mark class="hl-gap">Docker<span class="sr-only"> (falta)</span></mark>' in html
    assert '<mark class="hl-gap">mark</mark>' not in html
    assert '<mark class="hl-gap">class</mark>' not in html
    assert '<mark class="hl-gap">hit</mark>' not in html
    assert html.count("<mark ") == html.count("</mark>") == 3
    assert html.startswith('<p class="hl-legend" aria-hidden="true">')
    assert "hl-legend" not in _format_description("Stack: Go.", covered=["Python"], gaps=[])


def test_truncate_summary_respects_word_boundary_with_ellipsis() -> None:
    short = "Resumo curto com Python e Flask."
    assert _truncate_summary(short, limit=240) == short

    text = "Programa trainee para início de carreira com foco em código bem documentado e revisões técnicas."
    truncated = _truncate_summary(text, limit=72)
    assert truncated.endswith("…")
    assert "documentad…" not in truncated
    assert len(truncated) <= 73


def test_summary_decodes_entities_before_normalizing_and_truncating() -> None:
    raw = "<p>Python&nbsp;backend&#160;com\u00a0SQL &amp; Git.</p>"
    assert _truncate_summary(raw) == "Python backend com SQL & Git."
    long_text = "<p>" + "Tecnologia&nbsp;com&nbsp;Python&nbsp;e&nbsp;SQL.&nbsp;" * 20 + "</p>"
    summary = _truncate_summary(long_text, limit=72)
    assert "&nbsp;" not in summary
    assert "\u00a0" not in summary
    assert summary.endswith("…")
    assert len(summary) <= 73


def test_group_multicity_collapses_cities_and_keeps_protected_ids() -> None:
    jobs = [
        {
            "id": "g_sp",
            "source": "Gupy",
            "title": "Desenvolvedor Python Jr",
            "company": "NuvemSul",
            "location": "São Paulo, SP",
            "modality_label": "Híbrida",
            "url": "https://nuvemsul.gupy.io/job/1",
            "score": 92,
        },
        {
            "id": "g_cps",
            "source": "Gupy",
            "title": "Desenvolvedor Python Jr",
            "company": "NuvemSul",
            "location": "Campinas, SP",
            "modality_label": "Híbrida",
            "url": "https://nuvemsul.gupy.io/job/2",
            "score": 87,
        },
        {
            "id": "g_cwb",
            "source": "Gupy",
            "title": "Desenvolvedor Python Jr",
            "company": "NuvemSul",
            "location": "Curitiba, PR",
            "modality_label": "Híbrida",
            "url": "https://nuvemsul.gupy.io/job/3",
            "score": 80,
        },
        {
            "id": "g_conf_1",
            "source": "Catho",
            "title": "Desenvolvedor Python Jr",
            "company": "Confidencial",
            "location": "Recife, PE",
            "modality_label": "Híbrida",
            "score": 78,
        },
        {
            "id": "g_conf_2",
            "source": "Catho",
            "title": "Desenvolvedor Python Jr",
            "company": "Confidencial",
            "location": "Salvador, BA",
            "modality_label": "Híbrida",
            "score": 76,
        },
    ]

    grouped = group_multicity(jobs, protected_ids={"g_cwb"})
    ids = [j["id"] for j in grouped]
    # g_cps collapses into g_sp, g_cwb stays separate (protected), confidential listings never merge.
    assert ids == ["g_sp", "g_cwb", "g_conf_1", "g_conf_2"]
    assert grouped[0]["multi_city_locations"] == ["Campinas, SP"]
    assert grouped[0]["multi_city_variants"][0]["id"] == "g_cps"
    assert "g_cps" in grouped[0]["also_ids"]


def test_rerender_restores_filtered_jobs_and_applies_manual_modality_override(tmp_path: Path) -> None:
    import yaml

    from vagaxcore.core.storage import read_json, write_json

    data_dir = tmp_path / "data"
    out_dir = data_dir / "output"
    out_dir.mkdir(parents=True)
    base_cfg = yaml.safe_load((REPO_ROOT / "examples" / "tech-junior" / "config.yml").read_text(encoding="utf-8"))
    base_cfg["search"]["enrich_details"] = False
    (data_dir / "config.yml").write_text(yaml.safe_dump(base_cfg, allow_unicode=True, sort_keys=False), encoding="utf-8")
    (data_dir / "candidate_profile.yml").write_text(
        (REPO_ROOT / "examples" / "tech-junior" / "candidate_profile.yml").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    write_json(
        out_dir / "jobs.json",
        [
            {
                "id": "job_remote",
                "source": "Gupy",
                "title": "Desenvolvedor Backend Python Júnior",
                "company": "NuvemSul",
                "location": "Remoto",
                "modality": "remoto",
                "description": "Python, FastAPI, SQL e Docker.",
                "url": "https://example.com/r1",
            },
            {
                "id": "job_onsite",
                "source": "Gupy",
                "title": "Desenvolvedor Backend Python Júnior",
                "company": "FabricaTech",
                "location": "Recife, PE",
                "modality": "presencial",
                "description": "Python, FastAPI, SQL e Docker.",
                "url": "https://example.com/p1",
            },
        ],
    )

    # 1. Restrict to remote only -> onsite job is dropped, raw_jobs.json preserves both.
    base_cfg["search"]["preferred_modalities"] = ["remoto"]
    (data_dir / "config.yml").write_text(yaml.safe_dump(base_cfg, allow_unicode=True, sort_keys=False), encoding="utf-8")
    run_pipeline(data_dir, rerender=True, open_browser=False)
    jobs_after_remote = read_json(out_dir / "jobs.json", [])
    assert [j["id"] for j in jobs_after_remote] == ["job_remote"]
    assert (out_dir / "raw_jobs.json").exists()

    # 2. Switch back to "Tanto faz" ([]) -> onsite job reappears without rescraping!
    base_cfg["search"]["preferred_modalities"] = []
    (data_dir / "config.yml").write_text(yaml.safe_dump(base_cfg, allow_unicode=True, sort_keys=False), encoding="utf-8")
    run_pipeline(data_dir, rerender=True, open_browser=False)
    jobs_after_any = read_json(out_dir / "jobs.json", [])
    assert {j["id"] for j in jobs_after_any} == {"job_remote", "job_onsite"}

    # 3. Override onsite job modality manually to "remoto" and filter remote-only -> both kept with score updated.
    write_json(data_dir / "job_modalities.json", {"job_onsite": "remoto"})
    base_cfg["search"]["preferred_modalities"] = ["remoto"]
    (data_dir / "config.yml").write_text(yaml.safe_dump(base_cfg, allow_unicode=True, sort_keys=False), encoding="utf-8")
    run_pipeline(data_dir, rerender=True, open_browser=False)
    jobs_after_override = {j["id"]: j for j in read_json(out_dir / "jobs.json", [])}
    assert set(jobs_after_override) == {"job_remote", "job_onsite"}
    assert jobs_after_override["job_onsite"]["modality"] == "remoto"
    assert jobs_after_override["job_onsite"]["modality_source"] == "manual"
    assert jobs_after_override["job_onsite"]["location_score"] == 20


def _gupy_token(payload: str) -> str:
    return base64.urlsafe_b64encode(payload.encode("utf-8")).decode("ascii")


_GUPY_TOKEN = _gupy_token('{"jobId":2724028,"source":"gupy_portal"}')


def _gupy_job(url: str) -> dict:
    return {
        "id": "gupy_2724028",
        "source": "Gupy",
        "title": "Pessoa Desenvolvedora Backend Júnior",
        "company": "Acme",
        "location": "Curitiba, PR",
        "requisition_id": "2724028",
        "requisition_source": "Gupy",
        "url": url,
    }


@pytest.mark.parametrize(
    "path",
    [
        f"job/{_GUPY_TOKEN}?jobBoardSource=gupy_portal",
        f"job/{_GUPY_TOKEN.rstrip('=')}",
        f"job/{_GUPY_TOKEN.replace('=', '%3D')}",
        "jobs/2724028",
        "jobs/2724028?jobBoardSource=linkedin",
    ],
)
def test_deduplicate_reads_the_current_gupy_link_formats(path: str) -> None:
    from_board = {
        "id": "linkedin_9",
        "source": "LinkedIn",
        "title": "Dev Backend Jr",
        "company": "Acme",
        "location": "Brasil",
        "url": "https://www.linkedin.com/jobs/view/9",
        "apply_url": f"https://acme.gupy.io/{path}",
    }
    merged = deduplicate([_gupy_job("https://acme.gupy.io/job/2724028"), from_board])
    assert [job["id"] for job in merged] == ["gupy_2724028"]
    assert merged[0]["also_ids"] == ["linkedin_9"]


@pytest.mark.parametrize(
    "path",
    [
        f"job/{_gupy_token('{\"jobId\":2724029}')}",  # Another posting of the same company.
        f"job/{_gupy_token('{\"jobId\":null}')}",
        f"job/{_gupy_token('[2724028]')}",
        "job/eyJ_nao_e_json",
        "job/eyJ",
        "jobs/2724029",
    ],
)
def test_deduplicate_keeps_postings_with_another_or_unreadable_gupy_code(path: str) -> None:
    other = {
        "id": "linkedin_9",
        "source": "LinkedIn",
        "title": "Dev Backend Jr",
        "company": "Acme",
        "location": "Brasil",
        "apply_url": f"https://acme.gupy.io/{path}",
    }
    assert len(deduplicate([_gupy_job("https://acme.gupy.io/job/2724028"), other])) == 2


@pytest.mark.parametrize(
    "link",
    [
        "https://notgupy.io/job/2724028",
        "https://gupy.io.example/job/2724028",
        "https://example.com/?next=acme.gupy.io/job/2724028",
        "https://example.com/acme.gupy.io/job/2724028",
        "https://[acme.gupy.io/job/2724028",
    ],
)
def test_deduplicate_only_trusts_a_gupy_code_on_a_gupy_address(link: str) -> None:
    other = {
        "id": "linkedin_9",
        "source": "LinkedIn",
        "title": "Dev Backend Jr",
        "company": "Outra",
        "location": "Brasil",
        "apply_url": link,
    }
    assert len(deduplicate([_gupy_job("https://acme.gupy.io/job/2724028"), other])) == 2


def test_deduplicate_survives_a_deeply_nested_gupy_code() -> None:
    job = _gupy_job(f"https://acme.gupy.io/job/{_gupy_token('[' * 200_000)}")
    assert len(deduplicate([job])) == 1


def _tied_jobs(sources: list[str]) -> list[dict]:
    return [
        {
            "id": f"{source.lower()}_{n}",
            "source": source,
            "title": "Desenvolvedor Python Júnior",
            "company": f"Empresa {n}",
            "location": "Curitiba, PR",
            "modality": "presencial",
            "description": "Requisitos: Python, Git e SQL.",
            "url": f"https://{source.lower()}.example/{n}",
        }
        for n, source in enumerate(sources)
    ]


def test_order_and_fit_do_not_change_with_the_source() -> None:
    config = load_config(REPO_ROOT / "examples" / "tech-junior", packs_dir=REPO_ROOT / "packs")
    boards = ["Catho", "Gupy", "LinkedIn", "Quickin", "Sólides", "Trampos"]

    def ranking(sources: list[str], rank) -> list[tuple[str, int]]:
        jobs = score_all(_tied_jobs(sources), config)
        assert len(jobs) == len(boards)
        assert len({job["score"] for job in jobs}) == 1  # Otherwise nothing is tied.
        return [(job["company"], job["score"]) for job in rank(jobs)]

    for rank in (list, select_today_jobs):
        assert ranking(boards, rank) == ranking(boards[::-1], rank)


def test_ties_do_not_follow_the_collection_order() -> None:
    config = load_config(REPO_ROOT / "examples" / "tech-junior", packs_dir=REPO_ROOT / "packs")
    batch = _tied_jobs(["Gupy"] * 6)
    expected = [job["company"] for job in score_all(batch, config)]
    assert [job["company"] for job in score_all(batch[::-1], config)] == expected


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_browser_priority_ties_keep_the_server_order() -> None:
    script = (REPO_ROOT / "src/vagaxcore/web/static/job_priority.js").read_text(encoding="utf-8") + """
        const tied = [{ id: 'solides_1', score: 80, index: 0 }, { id: 'gupy_1', score: 80, index: 1 }];
        const ids = (jobs) => [...jobs].sort((a, b) => comparePriority(a, b)).map((job) => job.id);
        console.log(JSON.stringify([ids(tied), ids([...tied].reverse())]));
    """
    result = subprocess.run(  # noqa: S603
        [str(shutil.which("node")), "-e", script], check=True, capture_output=True, encoding="utf-8",
    )
    assert json.loads(result.stdout) == [["solides_1", "gupy_1"]] * 2


def test_vagas_page_sends_the_server_order_to_the_browser(tmp_path: Path) -> None:
    config = load_config(REPO_ROOT / "examples" / "tech-junior", packs_dir=REPO_ROOT / "packs")
    jobs = score_all(_tied_jobs(["Gupy", "Catho", "Quickin"]), config)
    render_static_pages(tmp_path, jobs, build_market_context(jobs, [], config), {}, config, "2026-12-31")
    page = BeautifulSoup((tmp_path / "vagas.html").read_text(encoding="utf-8"), "html.parser")
    sent = [json.loads(str(card["data-priority"])) for card in page.select(".job-item")]
    assert [(item["id"], item["index"]) for item in sent] == [(job["id"], n) for n, job in enumerate(jobs)]


@pytest.mark.parametrize(
    ("posted_at", "deadline", "kept"),
    [
        ("2026-10-01", "2027-01-15", True),
        ("2026-10-01", "2026-12-31", True),
        ("2026-10-01", "2026-12-30", False),
        ("2026-10-01", "", False),
        ("2026-10-01", "a combinar", False),
        ("2026-12-20", "", True),
    ],
)
def test_an_open_deadline_wins_over_the_age_of_the_job(posted_at: str, deadline: str, kept: bool) -> None:
    job = {"id": "1", "title": "Desenvolvedor Python", "posted_at": posted_at, "deadline": deadline}
    now = datetime(2026, 12, 31, 15, tzinfo=UTC)
    assert bool(filter_jobs([job], {"search": {"max_days": 30}}, now=now)) is kept


def test_the_last_day_to_apply_ends_at_midnight_in_brazil() -> None:
    """At 22:00 in Brasília it is already the next day in UTC."""
    job = {"id": "1", "title": "Desenvolvedor Python", "posted_at": "2026-10-01", "deadline": "2026-12-31"}
    config = {"search": {"max_days": 30}}
    assert filter_jobs([job], config, now=datetime(2027, 1, 1, 1, tzinfo=UTC))
    assert not filter_jobs([job], config, now=datetime(2027, 1, 1, 4, tzinfo=UTC))


def test_an_open_deadline_does_not_skip_the_other_filters() -> None:
    job = {"id": "1", "title": "Desenvolvedor Python Sênior", "posted_at": "2026-10-01", "deadline": "2027-01-15"}
    config = {"search": {"max_days": 30, "exclude_senior": True}}
    assert not filter_jobs([job], config, now=datetime(2026, 12, 31, 15, tzinfo=UTC))
