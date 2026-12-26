"""Tests for English/Excel proficiency alerts, CV transversal detection, and two-flow onboarding UX."""
from __future__ import annotations

import io
from pathlib import Path

import pytest

from vagaxcore import pipeline
from vagaxcore.core.config import load_config, load_pack
from vagaxcore.core.storage import write_json
from vagaxcore.onboarding import cv_parser, wizard
from vagaxcore.scoring import fit_engine, proficiency
from vagaxcore.web import server as server_mod


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Inglês fluente para reuniões globais.", "fluent"),
        ("Requisitos: Inglês avançado/fluente.", "fluent"),
        ("Inglês para conversação e escrita.", "fluent"),
        ("Inglês avançado obrigatório.", "advanced"),
        ("Advanced English required.", "advanced"),
        ("Inglês intermediário/avançado.", "advanced"),
        ("Inglês intermediário (B1/B2).", "intermediate"),
        ("Inglês técnico para leitura de documentação.", "basic"),
        ("Inglês básico desejável.", "basic"),
        ("Experiência com Python e SQL.", ""),
    ],
)
def test_detect_english_requirement(text: str, expected: str) -> None:
    assert proficiency.detect_english_requirement(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Excel avançado com VBA e macros.", "advanced"),
        ("Advanced Excel required.", "advanced"),
        ("Excel intermediário/avançado.", "advanced"),
        ("Excel intermediário.", "intermediate"),
        ("Excel básico.", "basic"),
        ("Experiência com Figma.", ""),
    ],
)
def test_detect_excel_requirement(text: str, expected: str) -> None:
    assert proficiency.detect_excel_requirement(text) == expected


def test_detect_cv_transversal_skills_avoids_word_false_positive() -> None:
    assert proficiency.detect_cv_transversal_skills("Every single word matters in English.") == []
    found = proficiency.detect_cv_transversal_skills(
        "Domínio de Pacote Office, Excel avançado, Word, PowerPoint, Google Workspace e Planilhas Google."
    )
    assert found == ["Pacote Office", "Excel", "Word", "PowerPoint", "Google Workspace", "Google Sheets"]


def test_evaluate_proficiencies_badges_and_alerts() -> None:
    job = {
        "title": "Analista de Dados Júnior",
        "description": "Inglês avançado obrigatório e Excel avançado com Power Query.",
    }
    lower_cfg = {"profile": {"english_level": "intermediate", "excel_level": "basic"}}
    res_gap = proficiency.evaluate_proficiencies(job, lower_cfg)
    assert res_gap["required_english"] == "advanced"
    assert res_gap["required_excel"] == "advanced"
    assert (res_gap["english_gap"], res_gap["excel_gap"]) == (True, True)
    assert {a["key"] for a in res_gap["alerts"]} == {"english_gap", "excel_gap"}
    assert res_gap["info_badges"] == []

    match_cfg = {"profile": {"english_level": "fluent", "excel_level": "advanced"}}
    res_ok = proficiency.evaluate_proficiencies(job, match_cfg)
    assert (res_ok["english_gap"], res_ok["excel_gap"]) == (False, False)
    assert res_ok["alerts"] == []
    assert [b["label"] for b in res_ok["info_badges"]] == ["Inglês: avançado ✓", "Excel: avançado ✓"]

    no_pref = proficiency.evaluate_proficiencies(job, {"profile": {}})
    assert (no_pref["english_gap"], no_pref["excel_gap"]) == (False, False)
    assert [b["label"] for b in no_pref["info_badges"]] == ["Inglês: avançado", "Excel: avançado"]


def test_cv_parser_detects_english_excel_and_transversal_without_inventing() -> None:
    pack = load_pack("tech-br")
    cv_text = "Python, SQL, Pacote Office, Excel intermediário e Inglês técnico."
    matched = cv_parser.match_cv_against_pack(cv_text, pack)
    assert matched["detected_english_level"] == "basic"
    assert matched["detected_excel_level"] == "intermediate"
    assert "pacote office" in {s.casefold() for s in matched["skills"]}
    assert "word" not in {s.casefold() for s in matched["skills"]}
    assert "google workspace" not in {s.casefold() for s in matched["skills"]}

    plain = cv_parser.match_cv_against_pack("Experiência com Python.", pack)
    assert plain["detected_english_level"] == ""
    assert plain["detected_excel_level"] == ""
    assert "Excel" not in plain["skills"]


def test_wizard_and_api_setup_save_clear_and_validate_proficiencies(tmp_path: Path) -> None:
    pack = load_pack("tech-br")
    cfg, prof = wizard.build_initial_files(
        pack_name="tech-br",
        pack=pack,
        display_name="Alex",
        level="junior",
        city="Curitiba",
        state_code="PR",
        area="data_ai",
        english_level="intermediate",
        excel_level="advanced",
    )
    assert cfg["profile"]["english_level"] == "intermediate"
    assert cfg["profile"]["excel_level"] == "advanced"
    assert "Excel" in prof["candidate"]["skills"]

    cfg_none, prof_none = wizard.build_initial_files(
        pack_name="tech-br",
        pack=pack,
        display_name="Alex",
        level="junior",
        city="Curitiba",
        state_code="PR",
        area="security",
    )
    assert "english_level" not in cfg_none["profile"]
    assert "excel_level" not in cfg_none["profile"]
    assert "Excel" not in prof_none["candidate"]["skills"]

    client = server_mod.create_app(tmp_path, include_entry_points=False).test_client()
    bad = client.post(
        "/api/setup",
        json={
            "pack": "tech-br",
            "area": "security",
            "target_levels": ["junior"],
            "english_level": "fluente-demais",
        },
    )
    assert bad.status_code == 400

    saved = client.post(
        "/api/setup",
        json={
            "pack": "tech-br",
            "area": "data_ai",
            "target_levels": ["junior"],
            "city": "Curitiba",
            "state_code": "PR",
            "skills": ["SQL"],
            "english_level": "basic",
            "excel_level": "intermediate",
        },
    )
    assert saved.status_code == 200
    loaded = load_config(tmp_path)
    assert loaded["profile"]["english_level"] == "basic"
    assert loaded["profile"]["excel_level"] == "intermediate"
    assert "Excel" in loaded["candidate"]["skills"]

    # Clearing removes stale levels instead of keep_manual_settings restoring them.
    cleared = client.post(
        "/api/setup",
        json={
            "pack": "tech-br",
            "area": "data_ai",
            "target_levels": ["junior"],
            "city": "Curitiba",
            "state_code": "PR",
            "skills": ["SQL"],
            "english_level": "",
            "excel_level": "",
        },
    )
    assert cleared.status_code == 200
    reloaded = load_config(tmp_path)
    assert "english_level" not in reloaded["profile"]
    assert "excel_level" not in reloaded["profile"]

    cv_bytes = "Python, SQL, Pacote Office, Excel avançado e Inglês intermediário.".encode()
    parsed = client.post(
        "/api/setup/parse-cv",
        data={"pack": "tech-br", "cv": (io.BytesIO(cv_bytes), "cv.txt")},
        content_type="multipart/form-data",
    )
    assert parsed.status_code == 200
    assert parsed.get_json()["detected_english_level"] == "intermediate"
    assert parsed.get_json()["detected_excel_level"] == "advanced"


def test_pipeline_and_single_job_attach_proficiency_alerts_without_changing_fit(tmp_path: Path) -> None:
    client = server_mod.create_app(tmp_path, include_entry_points=False).test_client()
    assert (
        client.post(
            "/api/setup",
            json={
                "pack": "tech-br",
                "area": "data_ai",
                "target_levels": ["junior"],
                "city": "São Paulo",
                "state_code": "SP",
                "skills": ["Python", "SQL"],
                "english_level": "basic",
                "excel_level": "basic",
            },
        ).status_code
        == 200
    )
    cfg_with = load_config(tmp_path)
    cfg_without = {**cfg_with, "profile": {k: v for k, v in cfg_with["profile"].items() if k not in ("english_level", "excel_level")}}
    job = {
        "id": "prof_1",
        "source": "Gupy",
        "title": "Analista de Dados Júnior",
        "location": "São Paulo, SP",
        "description": "Python, SQL, inglês avançado obrigatório e Excel avançado.",
    }
    scored_with = pipeline.score_all([job], cfg_with)[0]
    scored_without = pipeline.score_all([job], cfg_without)[0]
    assert scored_with["english_gap"] is True
    assert scored_with["excel_gap"] is True
    assert {a["key"] for a in scored_with["proficiency_alerts"]} == {"english_gap", "excel_gap"}
    assert scored_with["required_english"] == "advanced"
    assert scored_with["required_excel"] == "advanced"
    # Fit breakdown formula (45/20/20/15) must remain unaffected by English level.
    assert fit_engine.REQUIREMENTS_MAX == 45
    assert scored_with["seniority"] == scored_without["seniority"]
    assert scored_with["role"] == scored_without["role"]

    single = pipeline.evaluate_single_job(job, cfg_with)
    assert single["english_gap"] is True
    assert single["excel_gap"] is True

    write_json(tmp_path / "output" / "jobs.json", [scored_with])
    vagas_html = client.get("/vagas").get_data(as_text=True)
    assert 'id="f-english-ok"' in vagas_html
    assert "Pede inglês avançado" in vagas_html
    assert "Pede Excel avançado" in vagas_html
    assert 'data-english-gap="1"' in vagas_html


def test_onboarding_two_flows_and_edit_reimport_ui(tmp_path: Path) -> None:
    client = server_mod.create_app(tmp_path, include_entry_points=False).test_client()
    first = client.get("/configurar").get_data(as_text=True)
    for token in (
        'id="config-tabs"',
        "Perfil e busca",
        "Sistema e coleta",
        "Sobre e atualizações",
        'id="cfg-panel-perfil"',
        'id="cfg-panel-sistema" data-cfg-panel="sistema" aria-labelledby="cfg-tab-sistema" hidden',
        'id="cfg-panel-sobre" data-cfg-panel="sobre" aria-labelledby="cfg-tab-sobre" hidden',
        'id="system-info-section"',
        'id="about-section"',
        'id="atualizacoes"',
        'id="setup-form-legend"',
        '<strong class="form-legend-title">Legenda:</strong>',
        'class="req-star"',
        'class="rec-star"',
        'class="details-chevron"',
        'viewBox="0 0 12 12"',
        'id="setup-flow-chooser"',
        "Subir currículo (CV)",
        "Escolher opções pelo sistema",
        "Preenchimento automático",
        'id="cv-dropzone"',
        'class="file-input-hidden"',
        'id="cv-import-section" aria-label="Importar currículo" hidden',
        'id="setup-manual-panel" hidden',
        'id="area-skill-chips"',
        'id="transversal-skill-chips"',
        'id="s-english"',
        'id="s-excel"',
        'id="btn-save-and-run"',
        'href="https://github.com/Taresu/vagaxcore/releases"',
        "Obrigatório",
        "Recomendado",
        "Demais campos são opcionais",
    ):
        assert token in first, token
    assert "Preenche os campos abaixo" not in first
    assert 'class="req-badge req-required"' not in first
    assert 'id="saved-profile-summary"' not in first
    flow_fn = first.split("function setSetupFlow", 1)[1].split("document.querySelectorAll('[data-flow-btn]')", 1)[0]
    assert "scrollIntoView" not in flow_fn
    parse_fn = first.split("async function parseSelectedCv", 1)[1].split("document.getElementById('btn-parse-cv')", 1)[0]
    assert "scrollIntoView" not in parse_fn

    assert (
        client.post(
            "/api/setup",
            json={
                "pack": "tech-br",
                "area": "security",
                "target_levels": ["junior"],
                "city": "São Paulo",
                "state_code": "SP",
                "skills": ["Linux"],
                "english_level": "intermediate",
            },
        ).status_code
        == 200
    )
    edit = client.get("/configurar").get_data(as_text=True)
    assert 'id="saved-profile-summary"' in edit
    assert 'id="setup-flow-chooser"' in edit
    assert "Subir currículo (CV)" in edit
    assert "Escolher opções pelo sistema" in edit
    assert 'id="cv-import-section" aria-label="Importar currículo" hidden' in edit
    assert 'id="setup-manual-panel" hidden' in edit
    assert 'id="s-english"' in edit
    assert 'id="s-excel"' in edit
    assert 'id="area-skill-chips"' in edit
    assert 'id="transversal-skill-chips"' in edit


def test_recalculation_is_collecting_property(tmp_path: Path) -> None:
    recalc = server_mod._Recalculation(tmp_path)
    assert recalc.is_collecting is False
    with recalc.collection():
        assert recalc.is_collecting is True
    assert recalc.is_collecting is False


def test_modality_aware_source_queries_and_hints(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from types import SimpleNamespace

    from vagaxcore.sources import catho, gupy, linkedin_public, meuhome

    # Gupy filters workplaceType by preferred_modalities.
    cfg_remote = {"search": {"preferred_modalities": ["remoto"], "queries": ["python"]}}
    cfg_all = {"search": {"preferred_modalities": [], "queries": ["python"]}}
    assert gupy._workplace_filters(cfg_remote) == ("remote",)
    assert gupy._workplace_filters(cfg_all) == ("remote", "hybrid", "on-site")
    seen_workplaces: list[str] = []

    def fake_get(_url, params=None, **_k):
        seen_workplaces.append(params["workplaceType"])
        return SimpleNamespace(raise_for_status=lambda: None, json=lambda: {"data": [], "pagination": {"total": 0}})

    gupy.fetch(cfg_remote, get=fake_get, sleep=lambda _s: None)
    assert seen_workplaces == ["remote"]

    # Catho filters work_model passes when the filter works.
    monkeypatch.setattr(catho, "work_model_filter_works", lambda: True)
    assert catho._passes(cfg_remote) == (("remote", "remoto"),)
    assert catho._passes(cfg_all) == catho.WORK_MODEL_PASSES

    # LinkedIn skips city locations for remote-only when include_country is True.
    li_remote = {
        "search": {"preferred_modalities": ["remoto"]},
        "sources": {"linkedin_public": {"locations": ["Curitiba, PR"], "include_country": True}},
    }
    li_hybrid = {
        "search": {"preferred_modalities": ["hibrido"]},
        "sources": {"linkedin_public": {"locations": ["Curitiba, PR"], "include_country": True}},
    }
    assert all("location" not in s and "geoId" in s for s in linkedin_public.build_searches(li_remote, "python", 0))
    assert any("location" in s for s in linkedin_public.build_searches(li_hybrid, "python", 0))

    # MeuHome skips HTTP calls completely for presencial-only searches.
    called = False

    def fail_get(*_a, **_k):
        nonlocal called
        called = True
        raise AssertionError("MeuHome should not be fetched for presencial-only")

    monkeypatch.setattr(meuhome.requests, "get", fail_get)
    assert meuhome.fetch({"search": {"preferred_modalities": ["presencial"]}}) == []
    assert called is False

    # /api/setup allows empty city/state for remote-only and /configurar shows strategic source hints.
    client = server_mod.create_app(tmp_path, include_entry_points=False).test_client()
    saved = client.post(
        "/api/setup",
        json={
            "pack": "tech-br",
            "area": "programming",
            "target_levels": ["junior"],
            "preferred_modalities": ["remoto"],
            "city": "",
            "state_code": "",
            "skills": ["Python"],
        },
    )
    assert saved.status_code == 200
    loaded = load_config(tmp_path)
    assert loaded["search"]["location_priority"]["region_cities"] == []
    assert loaded["search"]["location_priority"]["state_code"] == ""

    html = client.get("/configurar").get_data(as_text=True)
    for token in (
        'id="badge-city-req"',
        'id="badge-state-req"',
        "(opcional — só remoto)",
        "descrições completas, prazos e modalidade",
        "foco em remoto e híbrido",
        "exclusivo Tech",
    ):
        assert token in html, token


def test_select_today_jobs_and_hoje_vagas_ux(tmp_path: Path) -> None:
    sample_jobs = [
        {
            "id": "talent",
            "title": "Banco de Talentos Dev",
            "score": 95,
            "talent_pool": True,
            "days_ago": 0,
            "seniority": 15,
            "role": 20,
            "location_score": 20,
        },
        {
            "id": "handled",
            "title": "Backend Júnior Já Candidatada",
            "score": 92,
            "talent_pool": False,
            "days_ago": 1,
            "seniority": 15,
            "role": 20,
            "location_score": 20,
        },
        {
            "id": "fresh_top",
            "title": "Backend Júnior Recente",
            "score": 84,
            "talent_pool": False,
            "days_ago": 1,
            "deadline_days": 2,
            "seniority": 15,
            "role": 20,
            "location_score": 20,
            "is_recommended": True,
        },
        {
            "id": "old_mid",
            "title": "Backend Pleno Antiga",
            "score": 68,
            "talent_pool": False,
            "days_ago": 15,
            "seniority": 10,
            "role": 10,
            "location_score": 15,
        },
    ]
    selected = pipeline.select_today_jobs(sample_jobs, handled_ids={"handled"}, limit=10)
    assert [j["id"] for j in selected] == ["fresh_top", "old_mid", "talent", "handled"]
    assert "today_reasons" not in sample_jobs[2]  # Does not mutate input dicts.
    reasons_text = " ".join(selected[0]["today_reasons"])
    assert "Fit alto (84)" in reasons_text
    assert "Prazo curto" in reasons_text

    # Render Hoje with 14 jobs and verify first 10 visible + pagination + reasons.
    many_jobs = [
        {
            "id": f"job_{i}",
            "source": "Gupy",
            "title": f"Dev Backend Júnior {i}",
            "company": f"Empresa {i}",
            "location": "Remoto",
            "modality_label": "Remota",
            "track": "backend",
            "track_label": "Backend",
            "score": 85 - i,
            "seniority": 15,
            "role": 20,
            "location_score": 20,
            "days_ago": 1,
            "is_recommended": (85 - i) >= 75,
        }
        for i in range(14)
    ]
    client = server_mod.create_app(tmp_path, include_entry_points=False).test_client()
    assert (
        client.post(
            "/api/setup",
            json={
                "pack": "tech-br",
                "area": "programming",
                "target_levels": ["junior"],
                "city": "São Paulo",
                "state_code": "SP",
                "skills": ["Python"],
            },
        ).status_code
        == 200
    )
    write_json(tmp_path / "output" / "jobs.json", many_jobs)

    hoje_html = client.get("/").get_data(as_text=True)
    assert "Seleção estratégica para Hoje" in hoje_html
    assert "Por que está em Hoje:" in hoje_html
    assert 'id="btn-today-more"' in hoje_html
    assert 'id="hoje-no-alerts"' in hoje_html
    assert 'data-today-index="9"' in hoje_html
    assert 'data-today-index="10"\n' in hoje_html or 'data-today-index="10"' in hoje_html
    assert hoje_html.count(" hidden\n        >") == 4

    vagas_html = client.get("/vagas").get_data(as_text=True)
    for token in (
        'class="filters-shell"',
        'id="btn-more-filters"',
        'id="filters-drawer"',
        'id="active-filters"',
        'class="results-bar"',
        'id="f-sort"',
        'id="btn-vagas-more"',
        'id="f-level"',
        'id="f-modality"',
        'id="f-min"',
        'id="f-source"',
        'id="f-track"',
        'id="f-contract"',
        'id="f-hide-talent"',
        'id="f-no-alerts"',
        'id="btn-clear-filters"',
    ):
        assert token in vagas_html, token


def test_group_shortcuts_by_platform_and_hoje_render(tmp_path: Path) -> None:
    raw = [
        {"label": "Gupy - Desenvolvedor Júnior", "url": "https://portal.gupy.io/job-search/term=dev", "platform": "gupy"},
        {"label": "LinkedIn - Software Engineer (BR)", "url": "https://www.linkedin.com/jobs/search/?keywords=dev"},
        {"label": "Gupy – Estágio Tech", "url": "https://portal.gupy.io/job-search/term=estagio", "platform": "gupy"},
        {"label": "Malicioso", "url": "javascript:alert(1)", "platform": "gupy"},
    ]
    groups = pipeline.group_shortcuts_by_platform(raw)
    assert [(g["key"], g["label"]) for g in groups] == [("gupy", "Gupy"), ("linkedin", "LinkedIn")]
    assert [item["label"] for item in groups[0]["items"]] == ["Desenvolvedor Júnior", "Estágio Tech"]
    assert [item["label"] for item in groups[1]["items"]] == ["Software Engineer (BR)"]

    client = server_mod.create_app(tmp_path, include_entry_points=False).test_client()
    assert (
        client.post(
            "/api/setup",
            json={
                "pack": "tech-br",
                "area": "programming",
                "target_levels": ["junior"],
                "city": "São Paulo",
                "state_code": "SP",
                "skills": ["Python"],
            },
        ).status_code
        == 200
    )
    hoje_html = client.get("/").get_data(as_text=True)
    assert 'class="shortcut-groups"' in hoje_html
    assert 'data-platform="gupy"' in hoje_html
    assert 'data-platform="linkedin"' in hoje_html
    assert "Atualizado em sem coleta ainda" not in hoje_html
    assert "Sem coleta ainda" in hoje_html


def test_nota_detalhada_rename_and_releases_link(tmp_path: Path) -> None:
    repo_root = Path(__file__).resolve().parents[1]
    client = server_mod.create_app(tmp_path, include_entry_points=False).test_client()
    assert (
        client.post(
            "/api/setup",
            json={
                "pack": "tech-br",
                "area": "programming",
                "target_levels": ["junior"],
                "city": "São Paulo",
                "state_code": "SP",
                "skills": ["Python"],
            },
        ).status_code
        == 200
    )
    write_json(
        tmp_path / "output" / "jobs.json",
        [
            {
                "id": "nd_1",
                "source": "Gupy",
                "title": "Dev Backend Júnior",
                "company": "Empresa Exemplo",
                "location": "Remoto",
                "modality_label": "Remota",
                "track": "backend",
                "track_label": "Backend",
                "score": 82,
                "seniority": 15,
                "role": 20,
                "location_score": 20,
            }
        ],
    )
    for route in ("/", "/vagas"):
        html = client.get(route).get_data(as_text=True)
        assert "Nota detalhada" in html
        assert "Raio-X" not in html
        assert "raio-X" not in html

    update_js = (repo_root / "src" / "vagaxcore" / "web" / "static" / "update.js").read_text(encoding="utf-8")
    assert "const RELEASES = 'https://github.com/Taresu/vagaxcore/releases';" in update_js
    assert "href: RELEASES" in update_js
    assert "byId('update-notes').href = RELEASES;" in update_js
    assert "info.release_url" not in update_js


def test_candidaturas_kanban_drag_drop_and_ptbr_funnel_labels(tmp_path: Path) -> None:
    client = server_mod.create_app(tmp_path, include_entry_points=False).test_client()
    resp = client.get("/candidaturas")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    for token in (
        'id="kanban-kpis"',
        'id="kanban-toolbar"',
        'id="k-q"',
        'id="k-origin"',
        'id="k-urgent-only"',
        'id="k-hide-closed"',
        'id="btn-new-application"',
        'id="kanban-card-dialog"',
        'id="kd-history"',
        'id="kanban-empty-notice"',
        'id="kanban-no-match"',
        "Origem / canal",
        "Quem indicou / contato",
        "origin-summary",
        "Data não verificada",
        "0 a 3 dias",
        "4 a 7 dias",
        "8 dias ou mais",
        "Nenhuma candidatura salva ainda.",
        "is-dragging-card",
        "kanban-drop-hint",
        "card.draggable = true",
        "is-drop-target",
        "Desfazer",
    ):
        assert token in html, token
    assert "innerHTML" not in html

    # Create, verify deletion, 404 on repeat, and CSRF guard on DELETE /api/applications/<job_id>.
    created = client.put(
        "/api/applications/kb_test_1",
        json={"status": "saved", "title": "Dev Backend Jr", "company": "Acme"},
    )
    assert created.status_code == 200
    assert "kb_test_1" in client.get("/api/applications").get_json()
    assert (
        client.delete("/api/applications/kb_test_1", headers={"Sec-Fetch-Site": "cross-site"}).status_code
        == 403
    )
    deleted = client.delete("/api/applications/kb_test_1")
    assert deleted.status_code == 200
    assert deleted.get_json() == {"deleted": "kb_test_1"}
    assert "kb_test_1" not in client.get("/api/applications").get_json()
    assert client.delete("/api/applications/kb_test_1").status_code == 404


def test_parse_cv_auto_pack_and_preference_overwrite_fields(tmp_path: Path) -> None:
    repo_root = Path(__file__).resolve().parents[1]
    tech_pack = load_pack("tech-br")
    sample_cv = cv_parser.extract_cv_text(repo_root / "examples" / "tech-junior" / "sample_cv.md")
    jr_match = cv_parser.match_cv_against_pack(sample_cv, tech_pack)
    assert jr_match["detected_display_name"] == "Alex Silva"
    assert jr_match["detected_city"] == "São Paulo"
    assert jr_match["detected_state_code"] == "SP"
    assert jr_match["detected_area"] == "programming"
    assert jr_match["detected_level"] == "junior"

    mid_match = cv_parser.match_cv_against_pack("Desenvolvedor Backend Pleno com Python e SQL.", tech_pack)
    assert mid_match["detected_level"] == "mid"
    sr_match = cv_parser.match_cv_against_pack("Engenheiro de Software Sênior com Go e Docker.", tech_pack)
    assert sr_match["detected_level"] == "senior"

    client = server_mod.create_app(tmp_path, include_entry_points=False).test_client()
    design_cv = (
        "Marina Costa\n"
        "Curitiba, PR\n"
        "UX/UI Designer Pleno com Figma, Photoshop, Illustrator, Prototipação, Pesquisa UX, "
        "Inglês avançado e Excel intermediário."
    ).encode()
    resp = client.post(
        "/api/setup/parse-cv",
        data={"pack": "tech-br", "auto_pack": "1", "cv": (io.BytesIO(design_cv), "marina.txt")},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["detected_pack"] == "design-br"
    assert data["detected_area"] == "design"
    assert data["detected_level"] == "mid"
    assert data["detected_display_name"] == "Marina Costa"
    assert data["detected_city"] == "Curitiba"
    assert data["detected_state_code"] == "PR"
    assert data["detected_english_level"] == "advanced"
    assert data["detected_excel_level"] == "intermediate"

    page = client.get("/configurar").get_data(as_text=True)
    parse_fn = page.split("async function parseSelectedCv", 1)[1].split("document.getElementById('btn-parse-cv')", 1)[0]
    for token in (
        "fd.append('auto_pack', '1');",
        "areaSelect.value = areaVal;",
        "applySelectedArea();",
        "specialtySelect.value =",
        "cityEl.value = data.detected_city;",
        "stateEl.value = data.detected_state_code;",
        "nameEl.value = data.detected_display_name;",
        "skillsInput.value = data.skills.join(', ');",
        "engEl.value = data.detected_english_level;",
        "exEl.value = data.detected_excel_level;",
    ):
        assert token in parse_fn, token
    assert "scrollIntoView" not in parse_fn


def test_vagas_deep_link_focus_and_short_description_notice(tmp_path: Path) -> None:
    client = server_mod.create_app(tmp_path, include_entry_points=False).test_client()
    assert (
        client.post(
            "/api/setup",
            json={
                "pack": "tech-br",
                "area": "programming",
                "target_levels": ["junior"],
                "city": "São Paulo",
                "state_code": "SP",
                "skills": ["Python"],
            },
        ).status_code
        == 200
    )
    short_desc = "Dev Backend Jr Acme São Paulo, SP"
    full_desc = "Requisitos: Python, SQL, FastAPI, Docker, Git e testes automatizados. " * 4
    write_json(
        tmp_path / "output" / "jobs.json",
        [
            {
                "id": "li_short_1",
                "source": "LinkedIn",
                "title": "Dev Backend Jr",
                "company": "Acme",
                "location": "São Paulo, SP",
                "modality_label": "Remota",
                "track": "backend",
                "track_label": "Backend",
                "score": 80,
                "description": short_desc,
                "role_html": short_desc,
                "url": "https://br.linkedin.com/jobs/view/dev-backend-jr-123456",
            },
            {
                "id": "gupy_full_1",
                "source": "Gupy",
                "title": "Dev Python Jr",
                "company": "Beta",
                "location": "Remoto",
                "modality_label": "Remota",
                "track": "backend",
                "track_label": "Backend",
                "score": 85,
                "description": full_desc,
                "role_html": full_desc,
                "url": "https://beta.gupy.io/job/999",
            },
        ],
    )
    html = client.get("/vagas").get_data(as_text=True)
    for token in (
        "focusDeepLinkedJob",
        'id="btn-diag-open-desc"',
        'id="btn-diag-open-url"',
        "job-item-focused",
        "Ver descrição completa",
        "Ler no site (LinkedIn) ↗",
        'data-click="toggleDesc" data-arg="2"',
        'id="desc-2"',
        "Descrição completa disponível apenas no site",
    ):
        assert token in html, token
    assert 'data-click="toggleDesc" data-arg="1"' not in html
    assert 'id="desc-1"' not in html


def test_scope_alert_label_and_appearance_palette_controls(tmp_path: Path) -> None:
    repo_root = Path(__file__).resolve().parents[1]
    client = server_mod.create_app(tmp_path, include_entry_points=False).test_client()
    assert (
        client.post(
            "/api/setup",
            json={
                "pack": "tech-br",
                "area": "programming",
                "target_levels": ["junior"],
                "city": "São Paulo",
                "state_code": "SP",
                "skills": ["Python"],
            },
        ).status_code
        == 200
    )
    write_json(
        tmp_path / "output" / "jobs.json",
        [
            {
                "id": "lbl_1",
                "source": "Gupy",
                "title": "Dev Python Jr",
                "company": "Acme",
                "location": "Remoto",
                "modality_label": "Remota",
                "track": "backend",
                "track_label": "Backend",
                "score": 82,
            }
        ],
    )
    for route in ("/", "/vagas"):
        html = client.get(route).get_data(as_text=True)
        assert "Ocultar acúmulo de função" in html
        assert "Sem alertas de desvio" not in html

    cfg_html = client.get("/configurar").get_data(as_text=True)
    for token in (
        'id="appearance-section"',
        'id="theme-mode-group"',
        'id="palette-picker-grid"',
        'data-theme-mode="dark"',
        'data-theme-mode="light"',
        'data-theme-mode="system"',
        'data-palette-pick="teal"',
        'data-palette-pick="ocean"',
        'data-palette-pick="indigo"',
        'data-palette-pick="purple"',
        'data-palette-pick="fuchsia"',
        'data-palette-pick="emerald"',
        'data-palette-pick="lime"',
        'data-palette-pick="amber"',
        'data-palette-pick="orange"',
        'data-palette-pick="red"',
        'data-palette-pick="rose"',
        'data-palette-pick="mono"',
    ):
        assert token in cfg_html, token
    assert 'id="font-picker-grid"' not in cfg_html

    theme_js = (repo_root / "src" / "vagaxcore" / "web" / "static" / "theme.js").read_text(encoding="utf-8")
    for token in (
        "toggleVagaXcoreTheme = function",
        "setVagaXcoreThemeMode",
        "setVagaXcorePalette",
        "vagaxcore-palette",
        "'purple'",
        "'fuchsia'",
        "'lime'",
        "'orange'",
        "'red'",
        "'mono'",
    ):
        assert token in theme_js, token

    styles_css = (repo_root / "src" / "vagaxcore" / "web" / "static" / "styles.css").read_text(encoding="utf-8")
    for palette in ("ocean", "indigo", "purple", "fuchsia", "emerald", "lime", "amber", "orange", "red", "rose", "mono"):
        assert f'[data-palette="{palette}"]' in styles_css
        assert f'[data-theme="light"][data-palette="{palette}"]' in styles_css

    assert "@font-face" in styles_css
    assert '"Space Grotesk"' in styles_css
    assert '"Plus Jakarta Sans"' in styles_css
    assert '"JetBrains Mono"' in styles_css

    import re

    font_files = sorted(set(re.findall(r'url\("\./fonts/([^"]+\.woff2)"\)', styles_css)))
    assert len(font_files) == 6
    fonts_dir = repo_root / "src" / "vagaxcore" / "web" / "static" / "fonts"
    assert {p.name for p in fonts_dir.glob("*.woff2")} == set(font_files)
    for fname in font_files:
        assert (fonts_dir / fname).is_file(), fname
        assert client.get(f"/static/fonts/{fname}").status_code == 200, fname

    assert "style.colorScheme = theme" in theme_js
    assert "PALETTE_BRAND" in theme_js
    assert "updateFavicon" in theme_js
    assert "color-scheme: dark;" in styles_css
    assert "color-scheme: light;" in styles_css
    assert "brand-mark-strand" in styles_css
    assert "brand-mark-core" in styles_css
    assert "--brand-accent" in styles_css
    assert "--brand-core" in styles_css
    for route in ("/", "/vagas", "/candidaturas", "/mercado", "/configurar"):
        page_html = client.get(route).get_data(as_text=True)
        assert '<meta name="color-scheme" content="dark light">' in page_html
        assert '<meta name="darkreader-lock">' in page_html
        assert "brand-mark-strand" in page_html
        assert "brand-mark-core" in page_html


def test_nav_shows_app_version_and_minimal_update_badge(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from vagaxcore import __version__

    monkeypatch.setattr(
        server_mod.scheduler,
        "schedule_status",
        lambda **_kwargs: {
            "platform": "linux",
            "available": True,
            "installed": False,
            "in_container": False,
            "frequency": "daily",
            "run_time": "08:30",
            "weekday": "mon",
            "host_command": "vxcore schedule install",
        },
    )
    repo_root = Path(__file__).resolve().parents[1]
    client = server_mod.create_app(tmp_path, include_entry_points=False).test_client()
    assert (
        client.post(
            "/api/setup",
            json={
                "pack": "tech-br",
                "area": "programming",
                "target_levels": ["junior"],
                "city": "São Paulo",
                "state_code": "SP",
                "skills": ["Python"],
            },
        ).status_code
        == 200
    )
    for route in ("/", "/configurar"):
        html = client.get(route).get_data(as_text=True)
        assert f'id="nav-version" title="Versão instalada · clique para ver atualizações">v{__version__}</a>' in html
        assert 'id="nav-generated-at"' in html
        assert "Local-first ·" not in html

    update_js = (repo_root / "src" / "vagaxcore" / "web" / "static" / "update.js").read_text(encoding="utf-8")
    assert "update-badge-dot" in update_js
    assert "function showBadge(" in update_js

    collect_js = (repo_root / "src" / "vagaxcore" / "web" / "static" / "collect.js").read_text(encoding="utf-8")
    assert "nav-generated-at" in collect_js
    assert "Local-first ·" not in collect_js

    cfg_html = client.get("/configurar").get_data(as_text=True)
    assert 'aria-controls="schedule-preview"' in cfg_html
    assert "Ocultar pré-visualização" in cfg_html


def test_strict_preferences_and_vagas_default_filters(tmp_path: Path) -> None:
    sample_jobs = [
        {
            "id": "jr_rem_clt",
            "title": "Desenvolvedor Python Júnior",
            "description": "Trabalho remoto CLT com Python.",
            "location": "Remoto",
            "modality": "remoto",
            "modality_label": "Remota",
            "contract_label": "CLT",
            "source": "Gupy",
        },
        {
            "id": "unspec_rem_clt",
            "title": "Desenvolvedor Python",
            "description": "Atuação remota CLT com Python e APIs.",
            "location": "Remoto",
            "modality": "remoto",
            "modality_label": "Remota",
            "contract_label": "CLT",
            "source": "Gupy",
        },
        {
            "id": "mid_rem_clt",
            "title": "Desenvolvedor Python Pleno",
            "description": "Trabalho remoto CLT.",
            "location": "Remoto",
            "modality": "remoto",
            "modality_label": "Remota",
            "contract_label": "CLT",
            "source": "Gupy",
        },
        {
            "id": "sr_rem_clt",
            "title": "Desenvolvedor Python Sênior",
            "description": "Trabalho remoto CLT.",
            "location": "Remoto",
            "modality": "remoto",
            "modality_label": "Remota",
            "contract_label": "CLT",
            "source": "Gupy",
        },
        {
            "id": "jr_unknown_mod",
            "title": "Desenvolvedor Python Júnior",
            "description": "Contrato CLT com Python.",
            "location": "Brasil",
            "modality": "",
            "modality_label": "Não identificada",
            "contract_label": "CLT",
            "source": "Catho",
        },
        {
            "id": "jr_unknown_ct",
            "title": "Desenvolvedor Python Júnior",
            "description": "Atuação remota com Python.",
            "location": "Remoto",
            "modality": "remoto",
            "modality_label": "Remota",
            "contract_label": "",
            "source": "LinkedIn",
        },
    ]

    strict_cfg = {
        "profile": {"target_levels": ["junior"]},
        "search": {
            "strict_preferences": True,
            "exclude_senior": False,
            "preferred_modalities": ["remoto"],
            "preferred_contracts": ["clt"],
        },
    }
    dropped: list[dict] = []
    kept = pipeline.filter_jobs(sample_jobs, strict_cfg, dropped=dropped)
    assert [j["id"] for j in kept] == ["jr_rem_clt", "unspec_rem_clt"]
    reasons = {d["id"]: d["reason"] for d in dropped}
    assert reasons["mid_rem_clt"] == pipeline.DROP_LEVEL_MISMATCH
    assert reasons["sr_rem_clt"] == pipeline.DROP_LEVEL_MISMATCH
    assert reasons["jr_unknown_mod"] == pipeline.DROP_MODALITY_MISMATCH
    assert reasons["jr_unknown_ct"] == pipeline.DROP_CONTRACT_MISMATCH

    non_strict_cfg = {
        "profile": {"target_levels": ["junior"]},
        "search": {
            "strict_preferences": False,
            "exclude_senior": False,
            "preferred_modalities": ["remoto"],
            "preferred_contracts": ["clt"],
        },
    }
    kept_relaxed = pipeline.filter_jobs(sample_jobs, non_strict_cfg)
    assert {j["id"] for j in kept_relaxed} == {
        "jr_rem_clt",
        "unspec_rem_clt",
        "mid_rem_clt",
        "sr_rem_clt",
        "jr_unknown_mod",
        "jr_unknown_ct",
    }
    relaxed_defaults = pipeline.build_vagas_default_filters(non_strict_cfg)
    assert relaxed_defaults["levels"] == ["junior"]
    assert relaxed_defaults["include_unspecified"] is True
    assert relaxed_defaults["modalities"] == ["Remota"]
    assert relaxed_defaults["contracts"] == ["CLT"]
    assert relaxed_defaults["english_ok"] is False

    client = server_mod.create_app(tmp_path, include_entry_points=False).test_client()
    saved = client.post(
        "/api/setup",
        json={
            "pack": "tech-br",
            "area": "programming",
            "target_levels": ["junior", "mid"],
            "preferred_modalities": ["remoto", "hibrido"],
            "preferred_contracts": ["clt"],
            "strict_preferences": True,
            "english_level": "intermediario",
            "city": "São Paulo",
            "state_code": "SP",
            "skills": ["Python"],
        },
    )
    assert saved.status_code == 200
    loaded = load_config(tmp_path)
    assert loaded["search"]["strict_preferences"] is True

    strict_defaults = pipeline.build_vagas_default_filters(loaded)
    assert strict_defaults["levels"] == ["junior", "mid"]
    assert strict_defaults["include_unspecified"] is False
    assert strict_defaults["modalities"] == ["Remota", "Híbrida"]
    assert strict_defaults["contracts"] == ["CLT"]
    assert strict_defaults["english_ok"] is True

    cfg_html = client.get("/configurar").get_data(as_text=True)
    assert 'id="s-strict-prefs"' in cfg_html
    assert 'name="strict_preferences" checked' in cfg_html

    vagas_html = client.get("/vagas").get_data(as_text=True)
    for token in (
        'id="vagas-default-filters"',
        'id="btn-apply-prefs"',
        '<option value="preferred">Meus níveis (',
        '<option value="preferred">Minhas modalidades (',
        "applyDefaultFilterValues",
        "isMatchingDefaultFilters",
        'params.set(\'all\', \'1\')',
    ):
        assert token in vagas_html, token
