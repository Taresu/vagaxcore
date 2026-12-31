"""Hardening from the v0.9.0 audit: LAN key, production server, CSP, PDF limits and pinned connections."""
from __future__ import annotations

import http.server
import re
import socket
import threading
from pathlib import Path

import pytest
import requests

from vagaxcore.onboarding import cv_parser, parsed_cv
from vagaxcore.sources import employer_page
from vagaxcore.web import server as server_mod
from vagaxcore.web.server import _new_access_key, create_app

REPO_ROOT = Path(__file__).resolve().parents[1]
LAN_PHONE = {"REMOTE_ADDR": "192.168.1.20"}
LAN_HOST = {"Host": "192.168.1.50:7433"}


def _data_dir(tmp_path: Path, server_lines: str = "") -> Path:
    data_dir = tmp_path / "data"
    (data_dir / "output").mkdir(parents=True)
    config = (REPO_ROOT / "examples" / "tech-junior" / "config.yml").read_text(encoding="utf-8")
    if server_lines:
        config = config.replace("  allow_lan: false", "  allow_lan: false\n" + server_lines)
    (data_dir / "config.yml").write_text(config, encoding="utf-8")
    profile = (REPO_ROOT / "examples" / "tech-junior" / "candidate_profile.yml").read_text(encoding="utf-8")
    (data_dir / "candidate_profile.yml").write_text(profile, encoding="utf-8")
    return data_dir


def test_another_device_on_the_wifi_needs_the_key_by_default(tmp_path: Path) -> None:
    data_dir = _data_dir(tmp_path)
    client = create_app(data_dir, allow_lan_ips=True).test_client()
    assert client.get("/api/jobs", headers=LAN_HOST, environ_base=LAN_PHONE).status_code == 503

    key = _new_access_key(data_dir / ".access_key")
    assert client.get("/api/jobs", headers=LAN_HOST, environ_base=LAN_PHONE).status_code == 401
    assert client.get("/", headers=LAN_HOST, environ_base=LAN_PHONE).status_code == 403
    exchange = client.get(f"/?k={key}", headers=LAN_HOST, environ_base=LAN_PHONE)
    assert exchange.status_code == 302
    assert client.get("/api/jobs", headers=LAN_HOST, environ_base=LAN_PHONE).status_code == 200

    # The computer itself never needs the key.
    assert create_app(data_dir).test_client().get("/api/jobs").status_code == 200


def test_the_key_on_the_wifi_can_still_be_turned_off(tmp_path: Path) -> None:
    data_dir = _data_dir(tmp_path, "  require_key_on_lan: false")
    client = create_app(data_dir, allow_lan_ips=True).test_client()
    assert client.get("/api/jobs", headers=LAN_HOST, environ_base=LAN_PHONE).status_code == 200


def test_in_a_container_the_gateway_needs_the_key_by_default(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """With the port published to the network, other devices can also arrive from the gateway address."""
    monkeypatch.setattr(server_mod, "_container_gateway", lambda: "172.17.0.1")
    gateway = {"REMOTE_ADDR": "172.17.0.1"}
    for value in (None, "", "0", "false"):
        if value is None:
            monkeypatch.delenv("VAGAXCORE_TRUST_CONTAINER_GATEWAY", raising=False)
        else:
            monkeypatch.setenv("VAGAXCORE_TRUST_CONTAINER_GATEWAY", value)
        data_dir = _data_dir(tmp_path / f"trust-{value}")
        client = create_app(data_dir, allow_lan_ips=True).test_client()
        key = _new_access_key(data_dir / ".access_key")
        assert client.get("/api/jobs", headers=LAN_HOST, environ_base=gateway).status_code == 401
        assert client.post("/api/access/pair", headers=LAN_HOST, environ_base=gateway).status_code == 403
        assert client.post("/api/access/revoke", headers=LAN_HOST, environ_base=gateway).status_code == 403
        assert client.get(f"/?k={key}", headers=LAN_HOST, environ_base=gateway).status_code == 302
        assert client.get("/api/jobs", headers=LAN_HOST, environ_base=gateway).status_code == 200


def test_compose_trusts_the_gateway_only_while_the_port_is_local() -> None:
    import yaml

    service = yaml.safe_load((REPO_ROOT / "docker-compose.yml").read_text(encoding="utf-8"))["services"]["vagaxcore"]
    assert service["environment"]["VAGAXCORE_TRUST_CONTAINER_GATEWAY"] == "1"
    assert service["ports"] and all(str(port).startswith("127.0.0.1:") for port in service["ports"])
    # The image alone cannot know how its port is published.
    assert "VAGAXCORE_TRUST_CONTAINER_GATEWAY" not in (REPO_ROOT / "Dockerfile").read_text(encoding="utf-8")


def test_an_untrusted_container_says_how_to_get_in(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(server_mod, "_container_gateway", lambda: "172.17.0.1")
    monkeypatch.delenv("VAGAXCORE_TRUST_CONTAINER_GATEWAY", raising=False)
    data_dir = _data_dir(tmp_path)
    server_mod._announce_remote_access(data_dir, "0.0.0.0", 7433, {"allow_lan": True})  # noqa: S104
    out = capsys.readouterr().out
    assert ".access_key" in out and "VAGAXCORE_TRUST_CONTAINER_GATEWAY=1" in out
    assert (data_dir / ".access_key").read_text(encoding="utf-8").strip() not in out

    monkeypatch.setenv("VAGAXCORE_TRUST_CONTAINER_GATEWAY", "1")
    server_mod._announce_remote_access(data_dir, "0.0.0.0", 7433, {"allow_lan": True})  # noqa: S104
    assert "VAGAXCORE_TRUST_CONTAINER_GATEWAY" not in capsys.readouterr().out


def test_in_a_trusted_container_the_host_computer_needs_no_key(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(server_mod, "_container_gateway", lambda: "172.17.0.1")
    monkeypatch.setenv("VAGAXCORE_TRUST_CONTAINER_GATEWAY", "1")
    client = create_app(_data_dir(tmp_path), allow_lan_ips=True).test_client()
    host = {"Host": "127.0.0.1:17440"}
    assert client.get("/api/jobs", headers=host, environ_base={"REMOTE_ADDR": "172.17.0.1"}).status_code == 200
    # Someone on the network, or anything behind a proxy, still needs the key.
    assert client.get("/api/jobs", headers=LAN_HOST, environ_base=LAN_PHONE).status_code == 503
    proxied = {**host, "X-Forwarded-For": "192.168.1.20"}
    assert client.get("/api/jobs", headers=proxied, environ_base={"REMOTE_ADDR": "172.17.0.1"}).status_code == 503


def test_lan_mode_creates_the_key_and_prints_the_link(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    data_dir = _data_dir(tmp_path)
    server_mod._announce_remote_access(data_dir, "0.0.0.0", 7433, {"allow_lan": True})  # noqa: S104
    key = (data_dir / ".access_key").read_text(encoding="utf-8").strip()
    assert key
    out = capsys.readouterr().out
    # The long-lived key stays on disk; the terminal points to pairing instead.
    assert "http://<IP-DESTE-COMPUTADOR>:7433/parear" in out
    assert key not in out and "?k=" not in out

    server_mod._announce_remote_access(data_dir, "127.0.0.1", 7433, {"allowed_hosts": ["pc.tailnet.ts.net"]})
    assert "https://pc.tailnet.ts.net/parear" in capsys.readouterr().out
    assert (data_dir / ".access_key").read_text(encoding="utf-8").strip() == key

    server_mod._announce_remote_access(data_dir, "0.0.0.0", 7433, {"require_key_on_lan": False})  # noqa: S104
    assert "sem chave" in capsys.readouterr().out


def test_other_devices_are_served_by_waitress(monkeypatch: pytest.MonkeyPatch) -> None:
    assert not server_mod._serves_other_devices("127.0.0.1", {})
    assert not server_mod._serves_other_devices("localhost", {})
    assert server_mod._serves_other_devices("0.0.0.0", {})  # noqa: S104
    assert server_mod._serves_other_devices("127.0.0.1", {"allowed_hosts": ["pc.tailnet.ts.net"]})
    assert server_mod._serves_other_devices("127.0.0.1", {"allow_lan": True})

    calls: list[tuple[str, dict]] = []
    import waitress

    monkeypatch.setattr(waitress, "serve", lambda app, **kwargs: calls.append(("waitress", kwargs)))

    class FakeApp:
        def run(self, **kwargs: object) -> None:
            calls.append(("flask", dict(kwargs)))

    server_mod._serve(FakeApp(), "127.0.0.1", 7433, remote=False)  # type: ignore[arg-type]
    server_mod._serve(FakeApp(), "0.0.0.0", 7433, remote=True)  # type: ignore[arg-type]  # noqa: S104
    assert [name for name, _ in calls] == ["flask", "waitress"]
    assert calls[1][1]["host"] == "0.0.0.0"  # noqa: S104


def test_every_page_runs_scripts_only_with_its_nonce(tmp_path: Path) -> None:
    client = create_app(_data_dir(tmp_path)).test_client()
    nonces = set()
    for route in ("/", "/vagas", "/candidaturas", "/mercado", "/configurar", "/guia-curriculo"):
        response = client.get(route)
        assert response.status_code == 200, route
        policy = response.headers["Content-Security-Policy"]
        assert "default-src 'self'" in policy
        assert "'unsafe-inline'" not in policy.split("script-src", 1)[1].split(";", 1)[0]
        nonce = re.search(r"'nonce-([\w-]+)'", policy).group(1)  # type: ignore[union-attr]
        nonces.add(nonce)
        page = response.get_data(as_text=True)
        for tag in re.findall(r"<script(?![^>]*\bsrc=)(?![^>]*application/json)[^>]*>", page, re.IGNORECASE):
            assert f'nonce="{nonce}"' in tag, (route, tag)
        assert not re.search(r"<[^>]+\son[a-z]+=", page, re.IGNORECASE), route
        assert '<a class="skip-link" href="#conteudo">' in page and 'id="conteudo"' in page, route
    assert len(nonces) == 6
    # The Kanban board scrolls sideways, so keyboard users must be able to focus it.
    assert re.search(r'id="kanban"[^>]*tabindex="0"', client.get("/candidaturas").get_data(as_text=True))


def test_actions_script_only_calls_known_handlers() -> None:
    script = (REPO_ROOT / "src" / "vagaxcore" / "web" / "static" / "actions.js").read_text(encoding="utf-8")
    allowed = set(re.findall(r"'(\w+)'", script.split("new Set([", 1)[1].split("])", 1)[0]))
    templates = (REPO_ROOT / "src" / "vagaxcore" / "web" / "templates").glob("*.j2")
    used = {name for path in templates for name in re.findall(r'data-(?:click|change)="(\w+)"', path.read_text(encoding="utf-8"))}
    assert used and used <= allowed


def test_reduced_motion_turns_off_app_animations() -> None:
    css = (REPO_ROOT / "src" / "vagaxcore" / "web" / "static" / "styles.css").read_text(encoding="utf-8")
    assert "@media (prefers-reduced-motion: reduce)" in css


class _Page:
    def __init__(self, calls: list[int], index: int) -> None:
        self.calls, self.index = calls, index

    def extract_text(self, **_kwargs: object) -> str:
        self.calls.append(self.index)
        return f"página {self.index} " + "x" * 100


class _Reader:
    is_encrypted = False

    def __init__(self, *_args: object) -> None:
        self.calls: list[int] = []
        self.pages = [_Page(self.calls, i) for i in range(500)]


def test_pdf_reading_stops_at_the_page_and_size_limits(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    readers: list[_Reader] = []
    monkeypatch.setattr(parsed_cv, "PdfReader", lambda *a: readers.append(_Reader()) or readers[-1])
    pdf = tmp_path / "cv.pdf"
    pdf.write_bytes(b"%PDF-1.4")
    text = cv_parser.extract_cv_text(pdf)
    assert readers[-1].calls == list(range(parsed_cv.MAX_PDF_PAGES))
    assert "página 39" in text and "página 40" not in text

    monkeypatch.setattr(parsed_cv, "MAX_PDF_TEXT_CHARS", 250)
    text = cv_parser.extract_cv_text(pdf)
    assert len(text) <= 250 + 2
    assert len(readers[-1].calls) == 3


@pytest.fixture
def local_page() -> int:
    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"<html>ok</html>")

        def log_message(self, *_args: object) -> None:
            return None

    httpd = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield int(httpd.server_address[1])
    httpd.shutdown()


def test_employer_pages_connect_only_to_the_address_that_was_checked(
    monkeypatch: pytest.MonkeyPatch, local_page: int
) -> None:
    monkeypatch.delenv("HTTP_PROXY", raising=False)
    monkeypatch.delenv("http_proxy", raising=False)
    monkeypatch.setenv("NO_PROXY", "*")

    def rebinding(host: str, port: int, **_kwargs: object) -> list:
        # The first DNS check said public; the connection's own lookup now says loopback.
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", port))]

    monkeypatch.setattr(employer_page, "_PIN_RESOLVER", rebinding)
    with pytest.raises(requests.ConnectionError):
        employer_page._public_get(f"http://jobs.example:{local_page}/", timeout=3, stream=True)

    # The same connection path works for an address that passes the check.
    monkeypatch.setattr(employer_page, "_is_disallowed_ip", lambda _ip: False)
    with employer_page._public_get(f"http://jobs.example:{local_page}/", timeout=3, stream=True) as response:
        assert response.status_code == 200
        assert response.content == b"<html>ok</html>"


def test_one_time_pairing_code_and_access_status(tmp_path: Path) -> None:
    data_dir = _data_dir(tmp_path)
    app = create_app(data_dir, allow_lan_ips=True)
    desktop = app.test_client()
    phone = app.test_client()

    # Desktop-only endpoints refuse LAN peers.
    assert phone.get("/api/access/status", headers=LAN_HOST, environ_base=LAN_PHONE).status_code == 403
    assert phone.post("/api/access/pair", headers=LAN_HOST, environ_base=LAN_PHONE).status_code == 403

    status = desktop.get("/api/access/status").get_json()
    assert status["require_key_on_lan"] is True
    assert status["pair_path"] == "/parear"

    issued = desktop.post("/api/access/pair")
    assert issued.status_code == 200
    code = issued.get_json()["code"]
    assert re.fullmatch(r"[A-Z2-9]{4}-[A-Z2-9]{4}", code)

    # Pairing page opens from LAN without cookie, with strict CSP and no inline event handlers.
    pair_get = phone.get("/parear", headers=LAN_HOST, environ_base=LAN_PHONE)
    assert pair_get.status_code == 200
    assert "Content-Security-Policy" in pair_get.headers
    assert not re.search(r"<[^>]+\son[a-z]+=", pair_get.get_data(as_text=True), re.IGNORECASE)

    # Valid code (case/hyphen insensitive) sets session cookie and unlocks API.
    ok_pair = phone.post(
        "/parear",
        data={"code": code.lower().replace("-", " ")},
        headers=LAN_HOST,
        environ_base=LAN_PHONE,
    )
    assert ok_pair.status_code == 302
    assert phone.get("/api/jobs", headers=LAN_HOST, environ_base=LAN_PHONE).status_code == 200

    # Replaying the exact same code fails.
    replay = app.test_client().post("/parear", data={"code": code}, headers=LAN_HOST, environ_base=LAN_PHONE)
    assert replay.status_code == 403

    # Rate limit triggers after repeated bad codes.
    attacker = app.test_client()
    codes = [
        attacker.post("/parear", json={"code": "BAD0-CODE"}, headers=LAN_HOST, environ_base=LAN_PHONE).status_code
        for _ in range(server_mod.KEY_RATE_LIMIT_MAX + 1)
    ]
    assert codes[-1] == 429


def _pairing(tmp_path: Path):
    app = create_app(_data_dir(tmp_path), allow_lan_ips=True)
    return app, app.test_client()


def test_pairing_codes_expire(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    app, desktop = _pairing(tmp_path)
    clock = [1_000_000.0]
    monkeypatch.setattr(server_mod.time, "time", lambda: clock[0])
    code = desktop.post("/api/access/pair").get_json()["code"]
    clock[0] += server_mod._PAIR_TTL_SECONDS + 1
    late = app.test_client().post("/parear", data={"code": code}, headers=LAN_HOST, environ_base=LAN_PHONE)
    assert late.status_code == 403


def test_many_wrong_codes_from_anywhere_drop_the_active_codes(tmp_path: Path) -> None:
    app, desktop = _pairing(tmp_path)
    code = desktop.post("/api/access/pair").get_json()["code"]
    # A local proxy passes Cf-Connecting-Ip through, so each guess can claim another address.
    for i in range(server_mod._PAIR_GLOBAL_FAILURES):
        spoofed = {"Host": "127.0.0.1:7433", "Cf-Connecting-Ip": f"203.0.113.{i}"}
        assert app.test_client().post("/parear", data={"code": f"ZZZZ-{i:04d}"}, headers=spoofed).status_code == 403
    after = app.test_client().post("/parear", data={"code": code}, headers=LAN_HOST, environ_base=LAN_PHONE)
    assert after.status_code == 403


def test_pairing_refuses_cross_site_posts_and_odd_json(tmp_path: Path) -> None:
    app, desktop = _pairing(tmp_path)
    code = desktop.post("/api/access/pair").get_json()["code"]
    phone = app.test_client()
    cross = {**LAN_HOST, "Sec-Fetch-Site": "cross-site"}
    assert phone.post("/parear", data={"code": code}, headers=cross, environ_base=LAN_PHONE).status_code == 403
    assert phone.post("/parear", json=["x"], headers=LAN_HOST, environ_base=LAN_PHONE).status_code == 403
    # The cross-site attempt did not use the code up.
    assert phone.post("/parear", data={"code": code}, headers=LAN_HOST, environ_base=LAN_PHONE).status_code == 302


def test_disconnecting_all_devices_rotates_the_key(tmp_path: Path) -> None:
    app, desktop = _pairing(tmp_path)
    phone = app.test_client()
    code = desktop.post("/api/access/pair").get_json()["code"]
    assert phone.post("/parear", data={"code": code}, headers=LAN_HOST, environ_base=LAN_PHONE).status_code == 302
    assert phone.get("/api/jobs", headers=LAN_HOST, environ_base=LAN_PHONE).status_code == 200
    unused = desktop.post("/api/access/pair").get_json()["code"]

    assert phone.post("/api/access/revoke", headers=LAN_HOST, environ_base=LAN_PHONE).status_code == 403
    assert desktop.post("/api/access/revoke").status_code == 200
    assert phone.get("/api/jobs", headers=LAN_HOST, environ_base=LAN_PHONE).status_code == 401
    assert app.test_client().post("/parear", data={"code": unused}, headers=LAN_HOST, environ_base=LAN_PHONE).status_code == 403


def test_the_container_host_can_generate_codes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(server_mod, "_container_gateway", lambda: "172.17.0.1")
    monkeypatch.setenv("VAGAXCORE_TRUST_CONTAINER_GATEWAY", "1")
    client = create_app(_data_dir(tmp_path), allow_lan_ips=True).test_client()
    gateway = {"headers": {"Host": "127.0.0.1:7433"}, "environ_base": {"REMOTE_ADDR": "172.17.0.1"}}
    assert client.post("/api/access/pair", **gateway).status_code == 200
    assert "btn-generate-pair-code" in client.get("/configurar", **gateway).get_data(as_text=True)
    assert client.post("/api/access/pair", headers=LAN_HOST, environ_base=LAN_PHONE).status_code == 403


def test_pip_lockfile_matches_uv_lock() -> None:
    """iniciar-windows.bat installs requirements-lock.txt when uv is missing; it must follow uv.lock."""
    import shutil
    import subprocess

    uv = shutil.which("uv")
    if not uv:
        pytest.skip("uv is not installed")
    exported = subprocess.run(  # noqa: S603
        [uv, "export", "--frozen", "--no-dev", "--no-emit-project", "--no-header"],
        cwd=REPO_ROOT, capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout

    def packages(text: str) -> list[str]:
        return [line.strip() for line in text.splitlines() if line.strip() and not line.strip().startswith("#")]

    committed = (REPO_ROOT / "requirements-lock.txt").read_text(encoding="utf-8")
    assert packages(committed) == packages(exported), (
        "requirements-lock.txt is out of date: uv export --frozen --no-dev --no-emit-project --output-file requirements-lock.txt"
    )
    build = (REPO_ROOT / "requirements-build.txt").read_text(encoding="utf-8")
    assert "hatchling==" in build and "editables==" in build and "--hash=sha256:" in build
