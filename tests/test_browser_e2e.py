"""The setup page in a real browser, on a copy of the project opened by the double-click launcher.

Slow and needs the network and Chromium, so it only runs with VAGAXCORE_BROWSER_E2E=1:

    uv sync --extra dev --extra playwright
    uv run playwright install chromium
"""
from __future__ import annotations

import os
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Iterator
from pathlib import Path

import pytest
import yaml

pytestmark = pytest.mark.skipif(
    os.environ.get("VAGAXCORE_BROWSER_E2E") != "1", reason="set VAGAXCORE_BROWSER_E2E=1 to run"
)

REPO_ROOT = Path(__file__).resolve().parents[1]
WINDOWS = sys.platform == "win32"
START_TIMEOUT = 300
PROFILE = {
    "display_name": "Alex Silva",
    "target_levels": ["junior"],
    "city": "Curitiba",
    "state_code": "PR",
    "skills": ["Figma", "Design gráfico", "Ilustração"],
}


def _copy_project(target: Path) -> None:
    """Copy only tracked files, so nobody's data/ or .env takes part in the test."""
    listed = subprocess.run(  # noqa: S603
        [shutil.which("git") or "git", "ls-files", "-z"], cwd=REPO_ROOT, check=True, capture_output=True,
    ).stdout.decode("utf-8")
    for name in filter(None, listed.split("\0")):
        if (REPO_ROOT / name).is_file():
            (target / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO_ROOT / name, target / name)


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _stop(proc: subprocess.Popen[bytes]) -> None:
    if WINDOWS:
        taskkill = shutil.which("taskkill") or "taskkill"
        subprocess.run([taskkill, "/F", "/T", "/PID", str(proc.pid)], check=False, capture_output=True)  # noqa: S603
    elif proc.poll() is None:
        os.killpg(proc.pid, signal.SIGTERM)
    proc.wait(timeout=30)


@pytest.fixture
def app(tmp_path: Path) -> Iterator[tuple[str, Path]]:
    """Open the app as a user does, from a folder with a space and an accent."""
    project = tmp_path / "João Silva" / "vaga xcore"
    _copy_project(project)
    port = _free_port()
    skip = ("VIRTUAL_ENV", "UV_PROJECT_ENVIRONMENT", "VAGAXCORE_DATA_DIR", "PYTHONPATH")
    env = {k: v for k, v in os.environ.items() if k not in skip}
    env.update(VAGAXCORE_NO_BROWSER="1", VAGAXCORE_NO_UPDATE_CHECK="1", PYTHONUNBUFFERED="1")
    launcher = ["cmd", "/c", "iniciar-windows.bat"] if WINDOWS else ["bash", "iniciar-linux.sh"]
    log_path = tmp_path / "launcher.log"
    url = f"http://127.0.0.1:{port}"
    with log_path.open("wb") as log:
        proc = subprocess.Popen(  # noqa: S603
            [*launcher, "--port", str(port)], cwd=project, env=env, stdin=subprocess.DEVNULL,
            stdout=log, stderr=subprocess.STDOUT, start_new_session=not WINDOWS,
        )
        try:
            deadline = time.monotonic() + START_TIMEOUT
            while True:
                try:
                    with urllib.request.urlopen(f"{url}/health", timeout=2):  # noqa: S310
                        break
                except (urllib.error.URLError, OSError):
                    if proc.poll() is not None or time.monotonic() > deadline:
                        pytest.fail("The launcher did not start the server:\n"
                                    + log_path.read_text(encoding="utf-8", errors="replace"))
                    time.sleep(0.5)
            yield url, project
        finally:
            _stop(proc)


def test_switching_from_tech_to_design_in_the_browser(app: tuple[str, Path], tmp_path: Path) -> None:
    from playwright.sync_api import expect, sync_playwright

    url, project = app
    shots = Path(os.environ.get("VAGAXCORE_SCREENSHOTS") or tmp_path / "screenshots")
    shots.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("VAGAXCORE_CHROMIUM") or None)
        page = browser.new_page(viewport={"width": 1366, "height": 768}, locale="pt-BR")
        errors: list[str] = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        # A script the Content-Security-Policy blocks shows up only in the console.
        page.on("console", lambda msg: msg.type == "error" and "Content Security Policy" in msg.text and errors.append(msg.text))

        # Settings saved by a version without areas: only technology tracks, and no area.
        saved = page.request.post(
            f"{url}/api/setup", data={**PROFILE, "pack": "tech-br", "tracks": ["backend", "fullstack"]},
        )
        assert saved.ok, saved.text()

        page.goto(f"{url}/configurar")
        page.locator("#flow-btn-manual").click()
        area = page.locator("#s-area")
        suggestion = page.get_by_text("Seleção sugerida a partir das suas preferências anteriores")
        expect(area).to_have_value("tech-br:programming")
        expect(suggestion).to_be_visible()
        page.screenshot(path=shots / "1-area-sugerida.png")

        # The bar offers to save from the top of the page, far from the button at the end of the form.
        bar = page.locator("#save-bar")
        expect(bar).to_be_hidden()
        area.select_option(label="Design")
        expect(bar).to_be_visible()
        expect(suggestion).to_have_count(0)
        expect(area).to_be_in_viewport()
        page.screenshot(path=shots / "2-barra-salvar.png")
        # The test must not depend on job sites: the collection below reads only the job added by hand.
        for source in page.locator('input[name="enabled_sources"]').all():
            source.set_checked(False)
        save = page.locator("#btn-save-setup")
        save.scroll_into_view_if_needed()
        expect(save).to_be_in_viewport()
        expect(bar).to_be_hidden()
        page.screenshot(path=shots / "3-botao-salvar.png")
        page.evaluate("window.scrollTo(0, 0)")
        bar.get_by_role("button", name="Salvar preferências").click()
        expect(page.locator("#setup-result")).to_contain_text("Perfil salvo (3 competências)")
        expect(page.locator("#setup-result")).to_be_in_viewport()
        expect(bar).to_be_hidden()
        page.screenshot(path=shots / "4-perfil-salvo.png")

        config = yaml.safe_load((project / "data" / "config.yml").read_text(encoding="utf-8"))
        assert config["pack"] == "design-br"
        assert config["profile"]["selected_area"] == "design"
        assert not [k for k, v in config["sources"].items() if isinstance(v, dict) and v.get("enabled")]

        page.reload()
        page.locator("#flow-btn-manual").click()
        expect(area).to_have_value("design-br:design")
        expect(suggestion).to_have_count(0)
        area.scroll_into_view_if_needed()
        expect(area).to_be_in_viewport()
        page.screenshot(path=shots / "5-depois-do-f5.png")

        # Without a resume, the person tells where each skill was used.
        page.locator("#evidence-block > summary").click()
        page.get_by_label("Onde usou: Figma").select_option(label="Usei no trabalho")
        expect(page.locator("#evidence-summary")).to_contain_text("1 no trabalho")
        bar.get_by_role("button", name="Salvar preferências").click()
        expect(page.locator("#setup-result")).to_contain_text("Perfil salvo (3 competências)")
        page.reload()
        page.locator("#flow-btn-manual").click()
        page.locator("#evidence-block > summary").click()
        expect(page.get_by_label("Onde usou: Figma")).to_have_value("experience")

        # The file watcher looks every 2 seconds: saving must not pass for a finished collection.
        page.wait_for_timeout(5_000)
        page.goto(f"{url}/vagas")
        expect(page.locator(".tab-status")).to_contain_text("aguardando coleta")
        page.screenshot(path=shots / "6-vagas-vazia.png")
        page.locator("#btn-run-empty").click()
        run_status = page.locator("#run-status-msg")
        expect(run_status).to_contain_text("As fontes não trouxeram nenhuma vaga", timeout=60_000)
        expect(page.locator(".tab-status")).not_to_contain_text("aguardando coleta")
        page.screenshot(path=shots / "7-busca-sem-vagas.png")

        added = page.request.post(f"{url}/api/jobs/manual", data={
            "title": "Designer Gráfico Júnior", "company": "Empresa Exemplo", "location": "Curitiba, PR",
            "description": "Criação de peças em Figma, ilustração e design gráfico.",
        })
        assert added.status == 201, added.text()
        page.goto(f"{url}/configurar")
        page.locator("#flow-btn-manual").click()
        page.locator("#btn-run-from-setup").click()
        expect(page.locator("#setup-run-status")).to_contain_text("Coleta concluída: 1 vaga mantida", timeout=60_000)

        see_jobs = page.get_by_role("link", name="Ver vagas")
        expect(see_jobs).to_be_in_viewport()
        page.screenshot(path=shots / "8-ver-vagas.png")
        see_jobs.click()
        expect(page.get_by_text("Designer Gráfico Júnior").first).to_be_visible()
        page.screenshot(path=shots / "9-vagas.png")

        page.set_viewport_size({"width": 390, "height": 780})
        page.goto(f"{url}/configurar")
        page.locator("#flow-btn-manual").click()
        area.select_option(label="QA")
        expect(bar).to_be_in_viewport()
        page.screenshot(path=shots / "10-celular.png")
        browser.close()

    assert errors == []


# Violations that lock people out of the content: missing names, broken ARIA, low contrast and the like.
BLOCKING_IMPACTS = ("serious", "critical")


def test_pages_have_no_serious_accessibility_violations(app: tuple[str, Path]) -> None:
    """Run axe-core (https://github.com/dequelabs/axe-core) on every screen, in both themes."""
    from playwright.sync_api import sync_playwright

    axe_path = os.environ.get("VAGAXCORE_AXE")
    if not axe_path:
        pytest.skip("set VAGAXCORE_AXE to the path of axe.min.js")
    axe = Path(axe_path).read_text(encoding="utf-8")
    url, _project = app

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("VAGAXCORE_CHROMIUM") or None)
        page = browser.new_page(viewport={"width": 1366, "height": 768}, locale="pt-BR")
        saved = page.request.post(f"{url}/api/setup", data={**PROFILE, "pack": "tech-br", "tracks": ["backend"]})
        assert saved.ok, saved.text()
        added = page.request.post(f"{url}/api/jobs/manual", data={
            "title": "Designer Gráfico Júnior", "company": "Empresa Exemplo", "location": "Curitiba, PR",
            "description": "Criação de peças em Figma, ilustração e design gráfico.",
        })
        assert added.status == 201, added.text()
        found: list[str] = []
        for path in ("/", "/vagas", "/candidaturas", "/mercado", "/configurar", "/guia-curriculo"):
            for scheme in ("dark", "light"):
                page.emulate_media(color_scheme=scheme, reduced_motion="reduce")
                page.goto(f"{url}{path}")
                # evaluate() runs outside the page, so the page's CSP does not block axe.
                page.evaluate(axe)
                result = page.evaluate("() => axe.run(document, { resultTypes: ['violations'] })")
                for violation in result["violations"]:
                    if violation["impact"] in BLOCKING_IMPACTS:
                        targets = ", ".join(str(node["target"]) for node in violation["nodes"][:3])
                        found.append(f"{path} ({scheme}): {violation['id']} [{violation['impact']}] {targets}")
        browser.close()

    assert found == [], "\n".join(found)
