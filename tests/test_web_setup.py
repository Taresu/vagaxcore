from __future__ import annotations

import io
from pathlib import Path

from vagaxcore.core.config import load_config
from vagaxcore.core.storage import write_json
from vagaxcore.web.server import create_app

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_first_run_redirects_home_to_configurar(tmp_path: Path) -> None:
    data_dir = tmp_path / "fresh_data"
    app = create_app(data_dir, include_entry_points=False)
    client = app.test_client()

    resp = client.get("/")
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/configurar")

    setup_resp = client.get("/configurar")
    assert setup_resp.status_code == 200
    body = setup_resp.get_data(as_text=True)
    assert "Configuração inicial" in body
    assert "Primeira execução detectada" in body
    assert 'id="setup-form"' in body


def test_parse_cv_upload_accepts_markdown_and_rejects_bad_files(tmp_path: Path) -> None:
    data_dir = tmp_path / "data"
    app = create_app(data_dir, include_entry_points=False)
    client = app.test_client()

    sample_cv = (REPO_ROOT / "examples" / "tech-junior" / "sample_cv.md").read_bytes()
    ok = client.post(
        "/api/setup/parse-cv",
        data={"pack": "tech-br", "cv": (io.BytesIO(sample_cv), "curriculo.md")},
        content_type="multipart/form-data",
    )
    assert ok.status_code == 200
    parsed = ok.get_json()
    assert "python" in [s.lower() for s in parsed["skills"]]
    assert parsed["detected_level"] == "junior"
    assert parsed["detected_tracks"]

    bad_ext = client.post(
        "/api/setup/parse-cv",
        data={"pack": "tech-br", "cv": (io.BytesIO(b"fake"), "curriculo.png")},
        content_type="multipart/form-data",
    )
    assert bad_ext.status_code == 400
    assert "Formato não suportado" in bad_ext.get_json()["error"]

    empty_txt = client.post(
        "/api/setup/parse-cv",
        data={"pack": "tech-br", "cv": (io.BytesIO(b"   "), "vazio.txt")},
        content_type="multipart/form-data",
    )
    assert empty_txt.status_code == 400
    assert "OCR" in empty_txt.get_json()["error"]

    traversal_name = client.post(
        "/api/setup/parse-cv",
        data={"pack": "tech-br", "cv": (io.BytesIO(sample_cv), "../../nested/curriculo.md")},
        content_type="multipart/form-data",
    )
    assert traversal_name.status_code == 200
    assert "python" in [s.lower() for s in traversal_name.get_json()["skills"]]

    bad_pack = client.post(
        "/api/setup/parse-cv",
        data={"pack": "../tech-br", "cv": (io.BytesIO(sample_cv), "curriculo.md")},
        content_type="multipart/form-data",
    )
    assert bad_pack.status_code == 400


def test_web_setup_saves_preferences_preserves_applications_and_blocks_csrf(tmp_path: Path) -> None:
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True)
    write_json(data_dir / "applications.json", {"job_1": {"status": "interview", "title": "Vaga Salva"}})

    app = create_app(data_dir, include_entry_points=False)
    client = app.test_client()

    # Cross-site CSRF must be blocked even on first run.
    csrf = client.post(
        "/api/setup",
        json={"pack": "tech-br", "display_name": "Evil", "level": "junior", "city": "SP", "state_code": "SP"},
        headers={"Sec-Fetch-Site": "cross-site"},
    )
    assert csrf.status_code == 403

    # Valid save creates config.yml + candidate_profile.yml and unlocks GET /.
    saved = client.post(
        "/api/setup",
        json={
            "pack": "tech-br",
            "display_name": "Marina Costa",
            "level": "estagio",
            "city": "Curitiba",
            "state_code": "PR",
            "metro_cities": ["Pinhais", "Colombo"],
            "tracks": ["security", "backend"],
            "skills": ["Python", "Linux", "Docker", "OWASP", "SQL"],
            "extra_exclusions": ["suporte", "comercial"],
            "affirmative_groups": ["mulheres"],
            "enabled_sources": ["gupy", "solides", "programathor"],
        },
    )
    assert saved.status_code == 200
    payload = saved.get_json()
    assert payload["ok"] is True
    assert payload["first_run"] is True
    assert payload["skills_count"] == 5

    assert client.get("/").status_code == 200
    cfg = load_config(data_dir)
    assert cfg["schema_version"] == 1
    assert cfg["profile"]["display_name"] == "Marina Costa"
    assert cfg["search"]["only_internships"] is True
    assert cfg["sources"]["gupy"]["enabled"] is True
    assert cfg["sources"]["catho"]["enabled"] is False
    assert (data_dir / "applications.json").exists()

    # Subsequent visit to /configurar prefills saved preferences.
    revisit = client.get("/configurar").get_data(as_text=True)
    assert "Preferências locais" in revisit
    assert "Marina Costa" in revisit
    assert "Curitiba" in revisit
