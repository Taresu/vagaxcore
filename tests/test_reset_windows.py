"""Tests for the Windows dev/QA reset helper script."""
from __future__ import annotations

import importlib.util
import zipfile
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _seed_fake_repo(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "pyproject.toml").write_text('[project]\nname = "vagaxcore"\n', encoding="utf-8")
    (root / "src" / "vagaxcore").mkdir(parents=True)
    (root / "src" / "vagaxcore" / "__init__.py").write_text('__version__ = "0.8.0"\n', encoding="utf-8")
    (root / "src" / "vagaxcore" / "__pycache__").mkdir()
    (root / "src" / "vagaxcore" / "__pycache__" / "a.pyc").write_bytes(b"")
    (root / "src" / "vagaxcore.egg-info").mkdir()
    (root / "src" / "vagaxcore.egg-info" / "PKG-INFO").write_text("Name: vagaxcore\n", encoding="utf-8")
    (root / "data").mkdir()
    (root / "data" / "config.yml").write_text("pack: tech-br\n", encoding="utf-8")
    (root / ".venv" / "Scripts").mkdir(parents=True)
    (root / ".venv" / "Scripts" / "python.exe").write_bytes(b"")
    (root / ".update").mkdir()
    (root / ".update" / "handoff.txt").write_text("x", encoding="utf-8")
    (root / "output").mkdir()
    (root / "output" / "index.html").write_text("<html></html>", encoding="utf-8")
    (root / ".pytest_cache").mkdir()
    (root / ".pytest_cache" / "v").write_text("1", encoding="utf-8")
    (root / ".git").mkdir()
    (root / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")


def test_reset_workspace_dry_run_and_remove(tmp_path: Path) -> None:
    mod = _load_module("reset_windows", REPO_ROOT / "scripts" / "reset_windows.py")
    repo = tmp_path / "repo"
    _seed_fake_repo(repo)

    preview = mod.reset_workspace(repo, dry_run=True, stop_processes=False, include_system=False)
    assert (repo / "data" / "config.yml").is_file()
    assert (repo / ".venv" / "Scripts" / "python.exe").is_file()
    assert len(preview["removed_paths"]) >= 7

    result = mod.reset_workspace(repo, dry_run=False, stop_processes=False, include_system=False)
    assert result["removed_paths"]
    for removed in ("data", ".venv", ".update", "output", ".pytest_cache", "src/vagaxcore.egg-info", "src/vagaxcore/__pycache__"):
        assert not (repo / removed).exists(), removed
    assert (repo / "pyproject.toml").is_file()
    assert (repo / "src" / "vagaxcore" / "__init__.py").is_file()
    assert (repo / ".git" / "HEAD").is_file()


def test_backup_and_restore_uv_binaries(tmp_path: Path) -> None:
    mod = _load_module("reset_windows", REPO_ROOT / "scripts" / "reset_windows.py")
    home = tmp_path / "home"
    local_bin = home / ".local" / "bin"
    cargo_bin = home / ".cargo" / "bin"
    local_bin.mkdir(parents=True)
    cargo_bin.mkdir(parents=True)
    for name in ("uv.exe", "uvw.exe", "uvx.exe"):
        (local_bin / name).write_bytes(b"bin")
    (cargo_bin / "uv.exe").write_bytes(b"bin")

    moved = mod.backup_uv_binaries(home)
    assert len(moved) == 4
    assert not (local_bin / "uv.exe").exists()
    assert not (cargo_bin / "uv.exe").exists()
    assert (home / ".local" / "bin-uv-backup" / "uv.exe").is_file()
    assert (home / ".cargo" / "bin-uv-backup" / "uv.exe").is_file()

    restored = mod.restore_uv_binaries(home)
    assert len(restored) == 4
    assert (local_bin / "uv.exe").is_file()
    assert (cargo_bin / "uv.exe").is_file()
    assert not (home / ".local" / "bin-uv-backup" / "uv.exe").exists()


def test_main_requires_confirmation_unless_yes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    mod = _load_module("reset_windows", REPO_ROOT / "scripts" / "reset_windows.py")
    repo = tmp_path / "repo"
    _seed_fake_repo(repo)
    monkeypatch.setattr(mod, "stop_repo_processes", lambda *_a, **_k: [])
    monkeypatch.setattr(mod, "remove_scheduled_task", lambda **_k: False)
    monkeypatch.setattr(mod, "uninstall_winget_uv", lambda **_k: False)
    monkeypatch.setattr(mod, "backup_uv_binaries", lambda *_a, **_k: [])
    monkeypatch.setattr(mod.shutil, "which", lambda _name: None)

    for reply in ("n", "nao"):
        monkeypatch.setattr("builtins.input", lambda _prompt, r=reply: r)
        assert mod.main(["--root", str(repo)]) == 0
        assert (repo / "data").is_dir()

    monkeypatch.setattr("builtins.input", lambda _prompt: "")
    assert mod.main(["--root", str(repo)]) == 0
    assert not (repo / "data").exists()

    (repo / "data").mkdir()
    monkeypatch.setattr("builtins.input", lambda _prompt: "s")
    assert mod.main(["--root", str(repo)]) == 0
    assert not (repo / "data").exists()


def test_rejects_non_vagaxcore_root(tmp_path: Path) -> None:
    mod = _load_module("reset_windows", REPO_ROOT / "scripts" / "reset_windows.py")
    other = tmp_path / "other"
    other.mkdir()
    with pytest.raises(ValueError, match="pyproject.toml"):
        mod._validate_repo_root(other)
    (other / "pyproject.toml").write_text('[project]\nname = "something-else"\n', encoding="utf-8")
    with pytest.raises(ValueError, match="vagaxcore"):
        mod._validate_repo_root(other)


def test_reset_bat_encoding_and_excluded_from_release_zip(tmp_path: Path) -> None:
    bat_bytes = (REPO_ROOT / "scripts" / "reset-windows.bat").read_bytes()
    assert not bat_bytes.startswith(b"\xef\xbb\xbf")
    assert bat_bytes.count(b"\r\n") == bat_bytes.count(b"\n")
    lower = bat_bytes.decode("utf-8").lower()
    for pattern in ("bypass", "| iex", "irm ", "%random%"):
        assert pattern not in lower, pattern

    builder = _load_module("build_release", REPO_ROOT / "scripts" / "build_release.py")
    archive_path = tmp_path / "vagaxcore.zip"
    builder.build_zip(REPO_ROOT, archive_path)
    with zipfile.ZipFile(archive_path) as archive:
        names = set(archive.namelist())
    assert "vagaxcore/scripts/reset_windows.py" not in names
    assert "vagaxcore/scripts/reset-windows.bat" not in names


def test_reset_workspace_handles_readonly_and_continues_on_locked_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import os
    import stat

    mod = _load_module("reset_windows", REPO_ROOT / "scripts" / "reset_windows.py")
    repo = tmp_path / "repo"
    _seed_fake_repo(repo)
    ro_file = repo / "data" / "readonly.txt"
    ro_file.write_text("locked-attr", encoding="utf-8")
    os.chmod(ro_file, stat.S_IREAD)

    real_remove = mod._remove_tree

    def flaky_remove(path: Path, *, retries: int = 6) -> None:
        if path.name == ".pytest_cache":
            raise PermissionError("simulated OneDrive lock")
        real_remove(path, retries=retries)

    monkeypatch.setattr(mod, "_remove_tree", flaky_remove)
    result = mod.reset_workspace(repo, dry_run=False, stop_processes=False, include_system=False)
    assert not (repo / "data").exists()
    assert [p.name for p, _ in result["failed_paths"]] == [".pytest_cache"]
