"""Starting the app when its port is already taken, by itself or by another program."""
from __future__ import annotations

import os
import shutil
import socket
import subprocess
import sys
import threading
from collections.abc import Iterator
from pathlib import Path

import pytest
from werkzeug.serving import make_server

from vagaxcore.web import server as server_mod

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def busy_port() -> Iterator[int]:
    """Another program listening on a port whose next one is free."""
    with socket.socket() as other:
        other.bind(("127.0.0.1", 0))
        other.listen()
        yield other.getsockname()[1]


@pytest.fixture
def started(monkeypatch: pytest.MonkeyPatch) -> dict[str, list]:
    """Record what run_server would serve and open, without serving."""
    calls: dict[str, list] = {"served": [], "opened": []}
    monkeypatch.setattr(server_mod, "_serve", lambda _app, host, port, **_k: calls["served"].append((host, port)))
    monkeypatch.setattr(server_mod.webbrowser, "open", lambda url: calls["opened"].append(url))
    monkeypatch.setattr(server_mod, "_open_browser_when_ready", lambda host, port: calls["opened"].append(port))
    monkeypatch.setattr(server_mod, "PORT_RELEASE_SECONDS", 0.1)
    return calls


def _configure(data_dir: Path, port: int) -> None:
    (data_dir / "config.yml").write_text(f"server:\n  port: {port}\n", encoding="utf-8")


def test_a_free_port_is_used_as_configured(tmp_path: Path, busy_port: int, started: dict[str, list]) -> None:
    free = server_mod._next_free_port("127.0.0.1", busy_port)
    _configure(tmp_path, free)
    server_mod.run_server(tmp_path, reload_watch=False)
    assert started["served"] == [("127.0.0.1", free)]


def test_another_program_on_the_port_moves_the_app_to_the_next_one(
    tmp_path: Path, busy_port: int, started: dict[str, list], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    _configure(tmp_path, busy_port)
    monkeypatch.setenv("VAGAXCORE_OPEN_BROWSER", "1")
    server_mod.run_server(tmp_path, reload_watch=False)

    [(_, port)] = started["served"]
    assert port > busy_port
    for thread in threading.enumerate():
        if thread is not threading.current_thread() and thread.daemon:
            thread.join(timeout=1)
    assert started["opened"] == [port]
    out = capsys.readouterr().out
    assert f"A porta {busy_port} já está em uso por outro programa" in out
    assert f"http://127.0.0.1:{port}" in out


def test_opening_the_app_twice_shows_the_one_already_open(
    tmp_path: Path, started: dict[str, list], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    running = make_server("127.0.0.1", 0, server_mod.create_app(tmp_path), threaded=True)
    threading.Thread(target=running.serve_forever, daemon=True).start()
    try:
        _configure(tmp_path, running.server_port)
        monkeypatch.setenv("VAGAXCORE_OPEN_BROWSER", "1")
        server_mod.run_server(tmp_path, reload_watch=False)
        assert started["served"] == []
        assert started["opened"] == [f"http://127.0.0.1:{running.server_port}"]
        assert "já está aberto" in capsys.readouterr().out
    finally:
        running.shutdown()


def test_opening_twice_finds_the_copy_that_had_to_move(
    tmp_path: Path, busy_port: int, started: dict[str, list], monkeypatch: pytest.MonkeyPatch,
) -> None:
    moved = server_mod._next_free_port("127.0.0.1", busy_port)
    running = make_server("127.0.0.1", moved, server_mod.create_app(tmp_path), threaded=True)
    threading.Thread(target=running.serve_forever, daemon=True).start()
    try:
        _configure(tmp_path, busy_port)
        monkeypatch.setenv("VAGAXCORE_OPEN_BROWSER", "1")
        server_mod.run_server(tmp_path, reload_watch=False)
        assert started["served"] == []
        assert started["opened"] == [f"http://127.0.0.1:{moved}"]
    finally:
        running.shutdown()


def test_another_copy_with_other_data_does_not_open_in_its_place(tmp_path: Path, started: dict[str, list]) -> None:
    other, mine = tmp_path / "other", tmp_path / "mine"
    other.mkdir()
    mine.mkdir()
    running = make_server("127.0.0.1", 0, server_mod.create_app(other), threaded=True)
    threading.Thread(target=running.serve_forever, daemon=True).start()
    try:
        _configure(mine, running.server_port)
        server_mod.run_server(mine, reload_watch=False)
        [(_, port)] = started["served"]
        assert port != running.server_port
    finally:
        running.shutdown()


def test_a_port_asked_for_by_hand_is_never_swapped(tmp_path: Path, busy_port: int, started: dict[str, list]) -> None:
    with pytest.raises(SystemExit) as error:
        server_mod.run_server(tmp_path, port=busy_port, reload_watch=False)
    assert started["served"] == []
    assert f"A porta {busy_port} já está em uso" in str(error.value)


def test_health_hides_the_data_folder(tmp_path: Path) -> None:
    client = server_mod.create_app(tmp_path).test_client()
    local = client.get("/health").get_json()
    assert str(tmp_path) not in str(local)
    remote = client.get("/health", headers={"Cf-Connecting-Ip": "203.0.113.9"}).get_json()
    assert "instance" not in remote


@pytest.mark.skipif(sys.platform == "win32", reason="Unix launcher")
@pytest.mark.parametrize(("code", "waits"), [(1, True), (0, False), (130, False)])
def test_the_window_stays_open_only_after_an_error(tmp_path: Path, code: int, waits: bool) -> None:
    import pty

    launcher = tmp_path / "iniciar-mac-linux.sh"
    shutil.copy(REPO_ROOT / "iniciar-mac-linux.sh", launcher)
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    fake_uv = fake_bin / "uv"
    fake_uv.write_text(f'#!/bin/sh\n[ "$1" = run ] && exit {code}\nexit 0\n', encoding="utf-8")
    fake_uv.chmod(0o755)

    keyboard, terminal = pty.openpty()
    try:
        proc = subprocess.Popen(  # noqa: S603
            ["bash", str(launcher)], stdin=terminal, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,  # noqa: S607
            env={**os.environ, "PATH": f"{fake_bin}{os.pathsep}{os.environ['PATH']}", "VAGAXCORE_NO_BROWSER": "1"},
        )
        os.write(keyboard, b"\n")
        out, _ = proc.communicate(timeout=20)
    finally:
        os.close(keyboard)
        os.close(terminal)
    assert proc.returncode == code
    assert ("Enter para fechar" in out) is waits
    assert "[1/3]" in out


def test_a_probe_that_reaches_itself_does_not_count_as_busy(monkeypatch: pytest.MonkeyPatch) -> None:
    """The system may give the probe the very port it is checking, and then it connects to itself."""

    def connect_from_the_same_port(address: tuple[str, int], **_kwargs: object) -> socket.socket:
        probe = socket.socket()
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        probe.bind(address)
        probe.connect(address)
        return probe

    with socket.socket() as finder:
        finder.bind(("127.0.0.1", 0))
        port = finder.getsockname()[1]
    monkeypatch.setattr(server_mod.socket, "create_connection", connect_from_the_same_port)
    assert server_mod._port_is_busy("127.0.0.1", port) is False
