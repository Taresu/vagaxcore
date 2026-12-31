"""Build the files attached to a GitHub release: vagaxcore.zip, the wheel and SHA256SUMS.txt."""
from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import subprocess
import tomllib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Everything a person needs to run VagaXcore, without dev, CI, Docker, docs, examples or repo settings.
LEFT_OUT = (
    "tests/",
    ".github/",
    "scripts/",
    "docs/",
    "LICENSES/",
    "examples/",
    "site/",
    "windows/",
    "cloudflare/",
    "wrangler.jsonc",
    ".dockerignore",
    ".env.example",
    ".gitattributes",
    ".gitignore",
    "ACKNOWLEDGMENTS.md",
    "AGENTS.md",
    "CHANGELOG.md",
    "CLAUDE.md",
    "CODE_OF_CONDUCT.md",
    "CONTRIBUTING.md",
    "Dockerfile",
    "docker-compose.yml",
    "README.en.md",
    "SECURITY.md",
)
ALL_LAUNCHERS = ("iniciar-windows.bat", "iniciar-mac.command", "iniciar-linux.sh", "iniciar-mac-linux.sh")
OS_ZIPS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    # filename: (root_launchers, app_launchers)
    "vagaxcore-windows.zip": (("iniciar-windows.bat",), ()),
    "vagaxcore-macos.zip": (("iniciar-mac.command",), ("iniciar-linux.sh",)),
    "vagaxcore-linux.zip": (("iniciar-linux.sh",), ()),
}


def _is_left_out(name: str) -> bool:
    return any(name.startswith(item) if item.endswith("/") else name == item for item in LEFT_OUT)


def tracked_files(root: Path, *, launchers: tuple[str, ...] | None = None) -> list[tuple[str, bool]]:
    """Tracked files and whether Git marks them as executable (Windows has no such bit)."""
    git = shutil.which("git") or "git"
    listing = subprocess.run(  # noqa: S603
        [git, "ls-files", "--stage", "-z"], cwd=root, check=True, capture_output=True, text=True, encoding="utf-8"
    ).stdout
    entries = [line.split("\t", 1) for line in listing.split("\0") if line]
    allowed_launchers = set(launchers) if launchers is not None else None
    return [
        (name, meta.startswith("100755"))
        for meta, name in entries
        if not _is_left_out(name) and (allowed_launchers is None or name not in ALL_LAUNCHERS or name in allowed_launchers)
    ]


def build_zip(
    root: Path,
    target: Path,
    *,
    launchers: tuple[str, ...] | None = None,
    root_launchers: tuple[str, ...] = (),
    app_layout: bool = False,
) -> None:
    """Zip the tracked runtime files under a single ``vagaxcore/`` folder."""
    top_level = set(root_launchers) | {"LICENSE"}
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, executable in tracked_files(root, launchers=launchers):
            arcname = f"vagaxcore/{name}" if not app_layout or name in top_level else f"vagaxcore/app/{name}"
            info = zipfile.ZipInfo(arcname, date_time=(2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (0o100755 if executable else 0o100644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, (root / name).read_bytes())


POLICY_NOTE = (
    "[Code signing policy](https://github.com/Taresu/vagaxcore/blob/main/SECURITY.md#code-signing-policy) · "
    "[Como desinstalar](https://github.com/Taresu/vagaxcore#primeiros-passos)\n"
)


def release_notes(changelog: str, version: str) -> str:
    """Return the changelog section of ``version``, with the links a download page needs."""
    match = re.search(rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|\Z)", changelog, re.MULTILINE | re.DOTALL)
    if not match or not match.group(1).strip():
        raise SystemExit(f"CHANGELOG.md has no section for {version}")
    return match.group(1).strip() + "\n\n---\n\n" + POLICY_NOTE


def build(root: Path, output: Path) -> list[Path]:
    """Build every release file into ``output``."""
    version = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    if f'__version__ = "{version}"' not in (root / "src/vagaxcore/__init__.py").read_text(encoding="utf-8"):
        raise SystemExit("pyproject.toml and __init__.py have different versions")
    output.mkdir(parents=True, exist_ok=True)
    notes = release_notes((root / "CHANGELOG.md").read_text(encoding="utf-8"), version)
    (output / "NOTES.md").write_text(notes, encoding="utf-8")
    archive = output / "vagaxcore.zip"
    build_zip(root, archive)
    os_archives: list[Path] = []
    for filename, (root_launchers, app_launchers) in OS_ZIPS.items():
        os_archive = output / filename
        build_zip(
            root,
            os_archive,
            launchers=root_launchers + app_launchers,
            root_launchers=root_launchers,
            app_layout=True,
        )
        os_archives.append(os_archive)
    subprocess.run(  # noqa: S603
        [shutil.which("uv") or "uv", "build", "--quiet", "--wheel", "--out-dir", str(output)], cwd=root, check=True
    )
    files = [archive, *os_archives, output / f"vagaxcore-{version}-py3-none-any.whl"]
    sums = "".join(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n" for path in files)
    (output / "SHA256SUMS.txt").write_text(sums, encoding="utf-8", newline="\n")
    return [*files, output / "SHA256SUMS.txt"]


def stage_windows_app(root: Path, target: Path) -> list[Path]:
    """Copy ``LICENSE`` and the runtime ``app/`` tree for the Windows installer."""
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True, exist_ok=True)
    copied: list[Path] = []
    for name, _executable in tracked_files(root, launchers=()):
        dest = target / name if name == "LICENSE" else target / "app" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / name, dest)
        copied.append(dest)
    return copied


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    parser.add_argument("--stage-windows-app", type=Path, default=None)
    args = parser.parse_args()
    if args.stage_windows_app is not None:
        staged_target = args.stage_windows_app.resolve()
        staged = stage_windows_app(ROOT, staged_target)
        print(f"Staged {len(staged)} files into {staged_target}")
    else:
        for path in build(ROOT, args.output.resolve()):
            print(path)
