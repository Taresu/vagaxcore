"""Launchers, macOS scheduling and the files published with a release."""
from __future__ import annotations

import hashlib
import importlib.util
import plistlib
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from vagaxcore import __version__
from vagaxcore.core import scheduler, updater
from vagaxcore.web import server as server_mod

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def builder():
    spec = importlib.util.spec_from_file_location("build_release", REPO_ROOT / "scripts" / "build_release.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(
    ("frequency", "expected"),
    [
        ("daily", [{"Hour": 8, "Minute": 30}]),
        ("weekdays", [{"Hour": 8, "Minute": 30, "Weekday": day} for day in range(1, 6)]),
        ("every_12h", [{"Hour": 8, "Minute": 30}, {"Hour": 20, "Minute": 30}]),
        ("every_6h", [{"Hour": hour, "Minute": 30} for hour in (2, 8, 14, 20)]),
        ("weekly", [{"Hour": 8, "Minute": 30, "Weekday": 0}]),
    ],
)
def test_launch_agent_for_every_frequency(tmp_path: Path, frequency: str, expected: list[dict]) -> None:
    agent = plistlib.loads(scheduler.render_launch_agent("/py thon", tmp_path, frequency=frequency, weekday="sun").encode())
    assert agent["StartCalendarInterval"] == expected
    assert agent["ProgramArguments"] == [
        "/py thon", "-m", "vagaxcore.cli", "run", "--no-open", "--scheduled", "--data-dir", str(tmp_path.resolve()),
    ]
    assert agent["RunAtLoad"] is False


def test_macos_schedule_install_status_and_remove(tmp_path: Path, monkeypatch) -> None:
    calls: list[list[str]] = []
    monkeypatch.setattr(scheduler.Path, "home", classmethod(lambda _cls: tmp_path))
    monkeypatch.setattr(scheduler.shutil, "which", lambda name: f"/bin/{name}")
    monkeypatch.setattr(scheduler, "_in_container", lambda: False)
    monkeypatch.setattr(
        scheduler.subprocess, "run",
        lambda cmd, **_k: calls.append(cmd) or SimpleNamespace(returncode=0, stdout="", stderr=""),
    )
    plist = tmp_path / "Library" / "LaunchAgents" / f"{scheduler.LAUNCH_AGENT}.plist"
    preview = scheduler.install_schedule(tmp_path, dry_run=True, platform_override="darwin")
    assert preview["platform"] == "macos"
    assert "StartCalendarInterval" in preview["plist"]
    assert not plist.exists()
    assert calls == []

    assert scheduler.install_schedule(tmp_path, platform_override="darwin")["installed"] is True
    assert plist.is_file()
    assert [call[1] for call in calls] == ["bootout", "bootstrap"]
    status = scheduler.schedule_status("darwin", data_dir=tmp_path)
    assert (status["platform"], status["available"], status["installed"]) == ("macos", True, True)
    assert scheduler.remove_schedule("darwin", data_dir=tmp_path) == {"platform": "macos", "removed": True}
    assert not plist.exists()


def test_windows_launcher_finishes_the_update_inside_one_block() -> None:
    raw_bytes = (REPO_ROOT / "iniciar-windows.bat").read_bytes()
    assert not raw_bytes.startswith(b"\xef\xbb\xbf")
    assert raw_bytes.count(b"\r\n") == raw_bytes.count(b"\n")
    text = raw_bytes.decode("utf-8").replace("\r\n", "\n")
    # cmd reads the file while running it, and the update replaces it: nothing may be read in between.
    block = text[text.index(f'if "%EXIT_CODE%"=="{updater.RESTART_EXIT_CODE}" ('):]
    block = block[: block.index("\n)")]
    assert 'for /f "usebackq tokens=1-3 delims=|" %%A in ("%VAGAXCORE_UPDATE_FILE%") do "%%A" -I "%%B" "%%C"' in block
    assert block.rstrip().endswith("goto run")
    assert 'set "VAGAXCORE_RELOAD_EXIT_CODE=76"' in text
    assert 'if "%EXIT_CODE%"=="76"' in text
    assert "\n:run\n" in text
    assert "sync --inexact" in text
    lower = text.lower()
    for pattern in ("bypass", "| iex", "irm ", "%random%", "vagaxcore_launcher"):
        assert pattern not in lower, pattern
    for line in text.splitlines():
        stripped = line.strip().lower()
        if not stripped or stripped.startswith(("echo", "rem ")):
            continue
        assert "winget install" not in stripped, line


def test_mac_launcher_is_executable_and_uses_unix_line_endings() -> None:
    listing = subprocess.run(  # noqa: S603
        ["git", "ls-files", "--stage", "iniciar-mac.command", "iniciar-linux.sh", "iniciar-mac-linux.sh"],  # noqa: S607
        cwd=REPO_ROOT, check=True, capture_output=True, text=True,
    ).stdout.splitlines()
    assert [line.split()[0] for line in listing] == ["100755", "100755", "100755"]
    assert b"\r\n" not in (REPO_ROOT / "iniciar-mac.command").read_bytes()
    if sys.platform != "win32":
        subprocess.run(["bash", "-n", str(REPO_ROOT / "iniciar-mac.command")], check=True)  # noqa: S603,S607


def test_release_zip_has_what_people_need_and_nothing_private(builder, tmp_path: Path) -> None:
    expected_common = {"LICENSE", "README.md", "TRADEMARK.md", "pyproject.toml", "requirements-build.txt", "requirements-lock.txt", "uv.lock", "packs/", "src/"}
    builder.build_zip(REPO_ROOT, tmp_path / "vagaxcore.zip")
    with zipfile.ZipFile(tmp_path / "vagaxcore.zip") as archive:
        names = {name.removeprefix("vagaxcore/") for name in archive.namelist()}
        modes = {info.filename: info.external_attr >> 16 for info in archive.infolist()}
    top_level = {name.split("/")[0] + ("/" if "/" in name else "") for name in names}
    assert top_level == expected_common | set(builder.ALL_LAUNCHERS)
    assert modes["vagaxcore/iniciar-mac.command"] & 0o111
    assert modes["vagaxcore/iniciar-linux.sh"] & 0o111
    assert modes["vagaxcore/iniciar-mac-linux.sh"] & 0o111

    app_common = {"README.md", "TRADEMARK.md", "pyproject.toml", "requirements-build.txt", "requirements-lock.txt", "uv.lock", "packs/", "src/"}
    for filename, (root_launchers, app_launchers) in builder.OS_ZIPS.items():
        os_zip = tmp_path / filename
        builder.build_zip(
            REPO_ROOT,
            os_zip,
            launchers=root_launchers + app_launchers,
            root_launchers=root_launchers,
            app_layout=True,
        )
        with zipfile.ZipFile(os_zip) as archive:
            os_names = {name.removeprefix("vagaxcore/") for name in archive.namelist()}
            os_modes = {info.filename: info.external_attr >> 16 for info in archive.infolist()}
        os_top = {name.split("/")[0] + ("/" if "/" in name else "") for name in os_names}
        assert os_top == set(root_launchers) | {"LICENSE", "app/"}, (filename, os_top)
        app_items = {
            name.removeprefix("app/").split("/")[0] + ("/" if "/" in name.removeprefix("app/") else "")
            for name in os_names
            if name.startswith("app/")
        }
        assert app_items == app_common | set(app_launchers), (filename, app_items)
        for launcher in root_launchers:
            if launcher.endswith((".sh", ".command")):
                assert os_modes[f"vagaxcore/{launcher}"] & 0o111, (filename, launcher)
        for launcher in app_launchers:
            if launcher.endswith((".sh", ".command")):
                assert os_modes[f"vagaxcore/app/{launcher}"] & 0o111, (filename, launcher)
        for excluded in set(builder.ALL_LAUNCHERS) - set(root_launchers) - set(app_launchers):
            assert excluded not in os_names and f"app/{excluded}" not in os_names, (filename, excluded)
        assert not any(name.startswith(("windows/", "app/windows/")) for name in os_names), filename
    assert not any(name.startswith("windows/") for name in names)


def test_each_system_zip_shows_only_its_own_launcher(builder) -> None:
    shown = {name: root_launchers for name, (root_launchers, _app) in builder.OS_ZIPS.items()}
    assert shown == {
        "vagaxcore-windows.zip": ("iniciar-windows.bat",),
        "vagaxcore-macos.zip": ("iniciar-mac.command",),
        "vagaxcore-linux.zip": ("iniciar-linux.sh",),
    }


@pytest.mark.skipif(sys.platform == "win32", reason="Unix launchers")
@pytest.mark.parametrize("name", ["iniciar-mac.command", "iniciar-mac-linux.sh"])
@pytest.mark.parametrize("folder", ["", "app"])
def test_other_unix_launchers_run_the_linux_one(tmp_path: Path, name: str, folder: str) -> None:
    """People who installed before 1.0.1 still open the old name."""
    shutil.copy(REPO_ROOT / name, tmp_path / name)
    (tmp_path / folder).mkdir(exist_ok=True)
    (tmp_path / folder / "iniciar-linux.sh").write_text('echo "novo:$*"\nexit 7\n', encoding="utf-8")
    proc = subprocess.run(  # noqa: S603
        ["bash", str(tmp_path / name), "--port", "1"], capture_output=True, text=True, check=False,  # noqa: S607
    )
    assert (proc.returncode, proc.stdout) == (7, "novo:--port 1\n")


@pytest.mark.parametrize("launcher", ["iniciar-linux.sh", "iniciar-mac-linux.sh"])
def test_an_installed_linux_folder_is_recognized_by_either_name(tmp_path: Path, launcher: str) -> None:
    from vagaxcore.core.updater import detect_install

    package = tmp_path / "app" / "src" / "vagaxcore"
    package.mkdir(parents=True)
    (tmp_path / "app" / "pyproject.toml").write_text("", encoding="utf-8")
    (tmp_path / launcher).write_text("", encoding="utf-8")
    assert detect_install(package, in_container=False).root == tmp_path.resolve()


def test_stage_windows_app_and_signpath_skeleton(builder, tmp_path: Path) -> None:
    stage = tmp_path / "stage-win"
    copied = builder.stage_windows_app(REPO_ROOT, stage)
    assert copied
    assert (stage / "LICENSE").is_file()
    assert (stage / "app" / "pyproject.toml").is_file()
    for launcher in builder.ALL_LAUNCHERS:
        assert not (stage / launcher).exists()
        assert not (stage / "app" / launcher).exists()
    assert not (stage / "windows").exists()
    assert not (stage / "app" / "windows").exists()

    launcher_c = (REPO_ROOT / "windows" / "launcher" / "vagaxcore_launcher.c").read_text(encoding="utf-8")
    assert "VAGAXCORE_UPDATE_FILE" in launcher_c
    assert "VAGAXCORE_RELOAD_EXIT_CODE" in launcher_c
    assert "DETACHED_PROCESS" in launcher_c  # Mentioned only in comment explaining why it is never passed.
    assert "CREATEPROCESS" not in launcher_c
    assert "CreateProcessW(" in launcher_c
    assert r"tools\\uv.exe" in launcher_c

    iss = (REPO_ROOT / "windows" / "installer" / "vagaxcore.iss").read_text(encoding="utf-8")
    assert "PrivilegesRequired=lowest" in iss
    assert "OutputBaseFilename=VagaXcore-Setup" in iss
    assert "{localappdata}\\VagaXcore" in iss
    assert "VersionInfoVersion={#AppVersion}.0" in iss
    assert "VersionInfoProductName=VagaXcore" in iss
    assert "VersionInfoProductVersion={#AppVersion}" in iss

    manifest = (REPO_ROOT / "windows" / "launcher" / "vagaxcore.manifest").read_text(encoding="utf-8")
    assert "activeCodePage" in manifest
    assert "asInvoker" in manifest

    rc = (REPO_ROOT / "windows" / "launcher" / "vagaxcore.rc").read_text(encoding="utf-8")
    assert "VERSIONINFO" in rc
    assert "VagaXcore.exe" in rc

    security = (REPO_ROOT / "SECURITY.md").read_text(encoding="utf-8")
    assert "## Code Signing Policy" in security
    # The SignPath Foundation program did not take the project, so no page may claim its certificate.
    assert "SignPath Foundation" not in security
    assert "SmartScreen" in security
    assert (
        "This program will not transfer any information to other networked systems "
        "unless specifically requested by the user or the person installing or operating it."
    ) in security

    for rel in ("site/index.html", "README.md", "README.en.md"):
        doc = (REPO_ROOT / rel).read_text(encoding="utf-8")
        assert "SECURITY.md#code-signing-policy" in doc, rel
        assert "SmartScreen" in doc, rel
        assert "SignPath Foundation" not in doc, rel

    workflow = (REPO_ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
    assert re.search(r"signpath/github-action-submit-signing-request@[0-9a-f]{40} # v3", workflow)
    assert "VagaXcore-Setup.exe" in workflow
    assert '--repo "$GITHUB_REPOSITORY"' in workflow


def test_release_notes_come_from_the_changelog(builder) -> None:
    text = "# Changelog\n\n## [Unreleased]\n\n## [0.4.0] - 2026-12-21\n\n### Added\n\n- One\n\n## [0.3.2] - 2026-12-21\n\n- Old\n"
    notes = builder.release_notes(text, "0.4.0")
    assert notes.startswith("### Added\n\n- One\n")
    assert "- Two" not in notes and "[Code signing policy](" in notes and "[Como desinstalar](" in notes
    with pytest.raises(SystemExit):
        builder.release_notes(text, "9.9.9")


def test_reload_waits_until_the_code_is_valid_again(tmp_path: Path) -> None:
    (tmp_path / "ok.py").write_text("x = 1\n", encoding="utf-8")
    assert server_mod._code_is_valid(tmp_path) is True
    (tmp_path / "merging.py").write_text("<<<<<<< HEAD\nx = 1\n", encoding="utf-8")
    assert server_mod._code_is_valid(tmp_path) is False


def test_website_example_uses_the_real_score() -> None:
    from vagaxcore.scoring.fit_engine import requirements_part

    # The same numbers are in cloudflare/worker.test.mjs, for site/score.js.
    expected = {5: [1, 10, 18, 27, 35, 44], 6: [0, 8, 15, 22, 30, 38, 45]}
    for total, points in expected.items():
        terms = [f"term {index}" for index in range(total)]
        assert [
            requirements_part(terms[:known], terms[known:])[0] for known in range(total + 1)
        ] == points



def test_website_explains_the_real_fit_rules() -> None:
    import re

    from vagaxcore.core.location_tiers import DEFAULT_SCORES
    from vagaxcore.scoring import fit_engine

    page = (REPO_ROOT / "site" / "fit" / "index.html").read_text(encoding="utf-8")

    def numbers(table_id: str) -> list[tuple[int, ...]]:
        table = page.split(f'id="{table_id}"', 1)[1].split("</table>", 1)[0]
        rows = [re.findall(r"<td>(\d+)</td>", row) for row in table.split("<tr>")]
        return [tuple(map(int, row)) for row in rows if row]

    tiers = ("region", "remote", "state", "country", "unknown", "international")
    assert numbers("tabela-local") == [(DEFAULT_SCORES[tier],) for tier in tiers]
    levels = ("junior", "mid", "unspecified", "misleading_junior", "senior", "internship", "specialist")
    rules = [fit_engine.SENIORITY_PROFILES["junior"][level] for level in levels]
    assert numbers("tabela-nivel") == [(points, cap or 85 + points) for points, cap, _ in rules]

    terms = [f"term {index}" for index in range(6)]
    assert fit_engine.requirements_part([], [])[0] == fit_engine.requirements_part(terms[:3], terms[3:])[0] == 22
    assert (fit_engine.AREA_MAX, fit_engine.AREA_BODY_ONLY, fit_engine.FEW_TERMS) == (20, 5, 6)
    job = {"title": "Analista de Dados Júnior", "location": "Recife, PE", "description": " ".join(terms)}
    config = {
        "target_roles": ["analista de dados"],
        "profile": {"target_levels": ["junior"]},
        "search": {"location_priority": {"region_cities": ["Curitiba"], "state_code": "pr"}},
    }
    parts = {"highlights": terms[:4], "canon": {}, "gaps": terms[4:], "evidence_terms": terms[:4]}
    assert fit_engine.fit(job, config, **parts)["score"] == 73
    assert fit_engine.fit({**job, "modality": "Remoto"}, config, **parts)["score"] == 85


def test_website_structured_data_matches_the_visible_page() -> None:
    import html
    import json
    import re

    page = (REPO_ROOT / "site" / "index.html").read_text(encoding="utf-8")
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
    assert len(blocks) == 1
    graph = {node["@type"]: node for node in json.loads(blocks[0])["@graph"]}

    app = graph["SoftwareApplication"]
    assert app["offers"]["price"] == "0"
    # Never mark up ratings or reviews the page does not show.
    assert "aggregateRating" not in app
    assert "review" not in app

    def text(fragment: str) -> str:
        return " ".join(html.unescape(re.sub(r"<[^>]+>", "", fragment)).split())

    # Search engines require FAQ markup to repeat the questions and answers people can read on the page.
    section = page.split('id="duvidas"', 1)[1].split("</section>", 1)[0]
    visible = [(text(q), text(a)) for q, a in re.findall(r"<details><summary>(.*?)</summary>(.*?)</details>", section, re.S)]
    marked = [(q["name"], text(q["acceptedAnswer"]["text"])) for q in graph["FAQPage"]["mainEntity"]]
    assert visible
    assert marked == visible

    lightbox = re.search(r'<img id="lightbox-img"[^>]*>', page)
    assert lightbox
    assert 'alt=""' not in lightbox.group(0)
    assert 'name="twitter:card" content="summary_large_image"' in page
    assert '<meta property="og:image:width" content="1280">' in page
    assert '<meta property="og:image:height" content="820">' in page
    sitemap = (REPO_ROOT / "site" / "sitemap.xml").read_text(encoding="utf-8")
    assert sitemap.count("<lastmod>") == 2
    assert "--require-hashes" in (REPO_ROOT / "iniciar-windows.bat").read_text(encoding="utf-8")
    assert "--hash=sha256:" in (REPO_ROOT / "requirements-lock.txt").read_text(encoding="utf-8")


def test_readme_images_exist_and_describe_themselves() -> None:
    for name in ("README.md", "README.en.md"):
        page = (REPO_ROOT / name).read_text(encoding="utf-8")
        images = re.findall(r'<(?:img|source)\b[^>]*?\b(?:src|srcset)="(?!https?:)([^"]+)"', page)
        assert "site/telas/hoje.webp" in images and "site/telas/hoje-escuro.webp" in images
        assert [image for image in images if not (REPO_ROOT / image).is_file()] == []
        for shown in re.findall(r'<img src="site/[^>]*>', page):
            assert re.search(r'alt="[^"]{10,}"', shown), shown


def test_the_fit_page_has_its_own_share_image() -> None:
    page = (REPO_ROOT / "site" / "fit" / "index.html").read_text(encoding="utf-8")
    image = (REPO_ROOT / "site" / "fit" / "og.png").read_bytes()
    width, height = (int.from_bytes(image[start : start + 4], "big") for start in (16, 20))
    assert image.startswith(b"\x89PNG")
    assert page.count("https://vagaxcore.thales-salata.dev/fit/og.png") == 2
    assert f'<meta property="og:image:width" content="{width}">' in page
    assert f'<meta property="og:image:height" content="{height}">' in page
    # The image repeats the example on the page.
    for points in ("30 de 45", "20 de 20", "8 de 20", "15 de 15", "73 de 100"):
        assert f"<td>{points}</td>" in page


def test_website_terms_have_their_published_count() -> None:
    import json

    source = (REPO_ROOT / "site" / "areas.js").read_text(encoding="utf-8")
    areas = json.loads(source.split("AREAS = ", 1)[1].rstrip().removesuffix(";"))
    rows = {
        line.split(" | ")[0].removeprefix("| "): line
        for line in (REPO_ROOT / "docs" / "TERMOS_DO_SITE.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("| ") and not line.startswith(("| Especialidade", "| ---"))
    }
    # The page shows the date of the published count.
    counted = re.search(r"Contagem feita em (\S+)", (REPO_ROOT / "docs" / "TERMOS_DO_SITE.md").read_text(encoding="utf-8"))
    assert counted and f"em {counted[1]}</a>" in (REPO_ROOT / "site" / "index.html").read_text(encoding="utf-8")
    # Run scripts/site_terms.py after changing site/areas.js.
    for specialties in areas.values():
        for specialty, terms in specialties.items():
            assert specialty in rows, specialty
            assert all(f" {term} " in rows[specialty] for term in terms), specialty


def test_website_example_lists_every_area_and_specialty_of_the_packs() -> None:
    import json

    from vagaxcore.core.config import load_pack

    source = (REPO_ROOT / "site" / "areas.js").read_text(encoding="utf-8")
    site = json.loads(source.split("AREAS = ", 1)[1].rstrip().removesuffix(";"))
    packs = {
        area["label"]: [specialty["label"] for specialty in area["specialties"]]
        for path in sorted((REPO_ROOT / "packs").glob("*.yml"))
        for area in load_pack(path.stem).get("areas", [])
    }
    assert set(site) == set(packs)
    for area, labels in packs.items():
        # The website may shorten a label ("Marca e identidade visual" is "Marca"), in the same order.
        assert len(site[area]) == len(labels), area
        assert all(label.startswith(name) for name, label in zip(site[area], labels, strict=True)), area


def test_website_example_uses_only_terms_the_packs_know() -> None:
    import json

    from vagaxcore.core.config import load_pack

    known = {
        term
        for pack in ("tech-br", "design-br")
        for terms in load_pack(pack)["keywords"].values()
        for term in terms
    }
    source = (REPO_ROOT / "site" / "areas.js").read_text(encoding="utf-8")
    areas = json.loads(source.split("AREAS = ", 1)[1].rstrip().removesuffix(";"))
    lists = [terms for specialties in areas.values() for terms in specialties.values()]
    assert all(1 < len(specialties) <= 6 for specialties in areas.values())  # Two rows of three.
    assert all(len(set(terms)) == 6 for terms in lists)  # Fewer would not start at 55.
    assert {term.lower() for terms in lists for term in terms} <= known


@pytest.mark.parametrize("name", ["hoje.png", "vagas-diagnostico.png"])
def test_images_used_by_the_published_article_stay_in_place(name: str) -> None:
    """The TabNews article about the project loads these two files from the main branch."""
    assert (REPO_ROOT / "docs" / "screenshots" / name).read_bytes().startswith(b"\x89PNG")


def test_site_screens_match_the_version_and_escape_old_copies() -> None:
    """A release needs new screenshots, and their address must change with them."""
    page = (REPO_ROOT / "site" / "index.html").read_text(encoding="utf-8")
    screens = sorted((REPO_ROOT / "site" / "telas").glob("*.webp"))
    digest = hashlib.sha256(b"".join(path.read_bytes() for path in screens)).hexdigest()[:10]
    shown = re.search(r'id="telas"[^>]*data-app-version="([^"]+)"', page)
    assert shown and shown[1] == __version__, "Run scripts/site_screens.py: the site shows screens of another version."
    addresses = re.findall(r'\./telas/([a-z-]+\.webp)(\?v=\w+)?', page)
    assert {name for name, _ in addresses} == {path.name for path in screens}
    assert {query for _, query in addresses} == {f"?v={digest}"}


def test_the_declared_license_is_the_same_everywhere() -> None:
    def read(name: str) -> str:
        return (REPO_ROOT / name).read_text(encoding="utf-8")

    assert read("LICENSE").lstrip().startswith("GNU AFFERO GENERAL PUBLIC LICENSE")
    assert read("LICENSES/MIT.txt").startswith("MIT License")
    assert 'license = { text = "AGPL-3.0-only" }' in read("pyproject.toml")
    for name in ("README.md", "README.en.md", "CONTRIBUTING.md", "site/index.html", "site/fit/index.html",
                 "src/vagaxcore/cli.py", "src/vagaxcore/web/templates/configurar.html.j2", "windows/launcher/vagaxcore.rc"):
        assert "AGPL-3.0" in read(name), name
        assert not re.search(r"MIT License|licença MIT, feito|Licença MIT<|Source \(MIT\)|License-MIT", read(name)), name
