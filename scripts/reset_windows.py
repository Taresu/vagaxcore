"""Reset local files and uv installation created after running iniciar-windows.bat.

Development/QA helper script (kept under scripts/ so release zips omit it).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import stat
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

WINDOWS_TASK_NAME = "VagaXcoreJobScout"
UV_BINARIES = ("uv.exe", "uvw.exe", "uvx.exe")
TOP_LEVEL_DIRS = ("data", ".venv", ".update", "output", ".pytest_cache", ".ruff_cache")
TARGET_PROCESS_NAMES = frozenset(
    {"python.exe", "pythonw.exe", "uv.exe", "vxcore.exe", "vagaxcore.exe", "cmd.exe"}
)
_UV_SUBDIRS = (".local", ".cargo")


def _validate_repo_root(root: Path) -> Path:
    resolved = Path(root).resolve()
    pyproject = resolved / "pyproject.toml"
    if not pyproject.is_file():
        raise ValueError(f"Diretório inválido (pyproject.toml não encontrado): {resolved}")
    content = pyproject.read_text(encoding="utf-8")
    if 'name = "vagaxcore"' not in content:
        raise ValueError(f"Diretório não parece ser o repositório vagaxcore: {resolved}")
    return resolved


def collect_targets(root: Path) -> list[Path]:
    """Return existing generated directories inside ``root`` that should be removed."""
    resolved = Path(root).resolve()
    targets: list[Path] = []
    for name in TOP_LEVEL_DIRS:
        candidate = resolved / name
        if candidate.exists():
            targets.append(candidate)

    egg_info = resolved / "src" / "vagaxcore.egg-info"
    if egg_info.exists():
        targets.append(egg_info)

    for sub in ("src", "tests"):
        base = resolved / sub
        if not base.is_dir():
            continue
        for dirpath, dirnames, _ in os.walk(base):
            if "__pycache__" in dirnames:
                targets.append(Path(dirpath) / "__pycache__")
                dirnames.remove("__pycache__")
    return targets


def _on_rm_error(func: Any, failed_path: str, _exc: BaseException) -> None:
    try:
        os.chmod(failed_path, stat.S_IWRITE)
    except OSError:
        pass
    func(failed_path)


def _remove_tree(path: Path, *, retries: int = 6) -> None:
    for attempt in range(retries):
        try:
            if path.is_dir() and not path.is_symlink():
                shutil.rmtree(path, onexc=_on_rm_error)
            elif path.exists() or path.is_symlink():
                try:
                    os.chmod(path, stat.S_IWRITE)
                except OSError:
                    pass
                path.unlink()
            return
        except PermissionError:
            if attempt == retries - 1:
                raise
            time.sleep(0.25 * (attempt + 1))


def _ancestor_pids(rows: list[dict[str, Any]], start_pid: int) -> set[int]:
    parent_map = {int(row["ProcessId"]): int(row.get("ParentProcessId") or 0) for row in rows}
    excluded: set[int] = set()
    current = start_pid
    while current and current not in excluded:
        excluded.add(current)
        current = parent_map.get(current, 0)
    return excluded


def stop_repo_processes(root: Path, *, dry_run: bool = False) -> list[int]:
    """Stop Windows processes running from ``root`` or its launcher."""
    if sys.platform != "win32":
        return []
    powershell = shutil.which("powershell")
    if not powershell:
        return []

    query = (
        "Get-CimInstance Win32_Process | "
        "Select-Object ProcessId, ParentProcessId, Name, ExecutablePath, CommandLine | "
        "ConvertTo-Json -Compress"
    )
    proc = subprocess.run(  # noqa: S603
        [powershell, "-NoProfile", "-NonInteractive", "-Command", query],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
        timeout=30,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000),
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        return []

    parsed = json.loads(proc.stdout)
    rows = parsed if isinstance(parsed, list) else [parsed]
    root_lower = str(Path(root).resolve()).lower()
    excluded = _ancestor_pids(rows, os.getpid())

    pids: list[int] = []
    for row in rows:
        pid = int(row.get("ProcessId") or 0)
        if not pid or pid in excluded:
            continue
        name = str(row.get("Name") or "").lower()
        if name not in TARGET_PROCESS_NAMES:
            continue
        exe = str(row.get("ExecutablePath") or "").lower()
        cmdline = str(row.get("CommandLine") or "").lower()
        if name == "cmd.exe":
            if root_lower in cmdline and "iniciar-windows.bat" in cmdline:
                pids.append(pid)
        elif root_lower in exe or root_lower in cmdline:
            pids.append(pid)

    if not dry_run and pids:
        taskkill = shutil.which("taskkill")
        if taskkill:
            for pid in pids:
                subprocess.run(  # noqa: S603
                    [taskkill, "/PID", str(pid), "/F"],
                    capture_output=True,
                    check=False,
                    timeout=15,
                )
            time.sleep(0.5)
    return pids


def remove_scheduled_task(*, dry_run: bool = False) -> bool:
    """Remove the Windows Task Scheduler entry if installed."""
    if sys.platform != "win32":
        return False
    schtasks = shutil.which("schtasks")
    if not schtasks:
        return False
    probe = subprocess.run(  # noqa: S603
        [schtasks, "/Query", "/TN", WINDOWS_TASK_NAME],
        capture_output=True,
        check=False,
        timeout=15,
    )
    if probe.returncode != 0:
        return False
    if not dry_run:
        subprocess.run(  # noqa: S603
            [schtasks, "/Delete", "/TN", WINDOWS_TASK_NAME, "/F"],
            capture_output=True,
            check=False,
            timeout=15,
        )
    return True


def uninstall_winget_uv(*, dry_run: bool = False) -> bool:
    """Uninstall astral-sh.uv via winget when it is installed there."""
    if sys.platform != "win32":
        return False
    winget = shutil.which("winget")
    if not winget:
        return False
    probe = subprocess.run(  # noqa: S603
        [winget, "list", "--id", "astral-sh.uv", "-e", "--source", "winget", "--accept-source-agreements"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
        timeout=60,
    )
    if probe.returncode != 0 or "astral-sh.uv" not in (probe.stdout or "").lower():
        return False
    if dry_run:
        return True
    proc = subprocess.run(  # noqa: S603
        [
            winget,
            "uninstall",
            "--id",
            "astral-sh.uv",
            "-e",
            "--source",
            "winget",
            "--accept-source-agreements",
            "--silent",
            "--purge",
            "--disable-interactivity",
        ],
        check=False,
        timeout=180,
    )
    return proc.returncode == 0


def _uv_bin_pairs(home: Path) -> list[tuple[Path, Path]]:
    base = Path(home)
    return [(base / sub / "bin", base / sub / "bin-uv-backup") for sub in _UV_SUBDIRS]


def backup_uv_binaries(home: Path, *, dry_run: bool = False) -> list[tuple[Path, Path]]:
    """Move standalone uv binaries out of user bin folders into sibling backup folders."""
    moved: list[tuple[Path, Path]] = []
    for bin_dir, backup_dir in _uv_bin_pairs(home):
        for name in UV_BINARIES:
            src = bin_dir / name
            if not src.is_file():
                continue
            dst = backup_dir / name
            moved.append((src, dst))
            if not dry_run:
                backup_dir.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(dst))
    return moved


def restore_uv_binaries(home: Path, *, dry_run: bool = False) -> list[tuple[Path, Path]]:
    """Restore previously backed-up standalone uv binaries."""
    restored: list[tuple[Path, Path]] = []
    for bin_dir, backup_dir in _uv_bin_pairs(home):
        for name in UV_BINARIES:
            src = backup_dir / name
            if not src.is_file():
                continue
            dst = bin_dir / name
            restored.append((src, dst))
            if not dry_run:
                bin_dir.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(dst))
    return restored


def reset_workspace(
    root: Path,
    *,
    home: Path | None = None,
    dry_run: bool = False,
    stop_processes: bool = True,
    include_system: bool = True,
) -> dict[str, Any]:
    """Reset generated project files and optionally uninstall/hide uv and scheduled task."""
    resolved = _validate_repo_root(root)
    stopped_pids = stop_repo_processes(resolved, dry_run=dry_run) if stop_processes else []
    targets = collect_targets(resolved)
    removed_paths: list[Path] = []
    failed_paths: list[tuple[Path, str]] = []
    if dry_run:
        removed_paths = targets
    else:
        for path in targets:
            try:
                _remove_tree(path)
                removed_paths.append(path)
            except OSError as exc:
                failed_paths.append((path, str(exc)))

    removed_task = False
    uninstalled_winget_uv = False
    backed_up_uv: list[tuple[Path, Path]] = []
    if include_system:
        removed_task = remove_scheduled_task(dry_run=dry_run)
        uninstalled_winget_uv = uninstall_winget_uv(dry_run=dry_run)
        backed_up_uv = backup_uv_binaries(home or Path.home(), dry_run=dry_run)

    remaining_uv = shutil.which("uv") if include_system and not dry_run else None
    return {
        "root": resolved,
        "stopped_pids": stopped_pids,
        "removed_paths": removed_paths,
        "failed_paths": failed_paths,
        "removed_task": removed_task,
        "uninstalled_winget_uv": uninstalled_winget_uv,
        "backed_up_uv": backed_up_uv,
        "remaining_uv": remaining_uv,
    }


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def _print_summary(result: dict[str, Any], *, dry_run: bool) -> None:
    prefix = "[DRY-RUN] " if dry_run else ""
    print(f"{prefix}Resumo para: {result['root']}")
    if result["stopped_pids"]:
        action = "Seriam encerrados" if dry_run else "Processos encerrados"
        print(f"  - {action}: {result['stopped_pids']}")
    if result["removed_paths"]:
        action = "Seriam removidos" if dry_run else "Removidos"
        print(f"  - {action} ({len(result['removed_paths'])}):")
        for path in result["removed_paths"]:
            print(f"      {path}")
    else:
        print("  - Nenhum arquivo/pasta gerado encontrado no repositório.")
    if result.get("failed_paths"):
        print(f"  - ATENÇÃO: não foi possível remover ({len(result['failed_paths'])}):")
        for path, err in result["failed_paths"]:
            print(f"      {path} ({err})")
        print("    Pause/feche o OneDrive ou feche janelas do Explorador abertas nessa pasta e tente novamente.")
    if result["removed_task"]:
        verb = "Seria removida" if dry_run else "Removida"
        print(f"  - Tarefa agendada {WINDOWS_TASK_NAME}: {verb}.")
    if result["uninstalled_winget_uv"]:
        verb = "Seria desinstalado" if dry_run else "Desinstalado"
        print(f"  - uv via winget (astral-sh.uv): {verb}.")
    if result["backed_up_uv"]:
        action = "Seriam movidos para backup" if dry_run else "Movidos para backup"
        print(f"  - Binários uv ({action}):")
        for src, dst in result["backed_up_uv"]:
            print(f"      {src} -> {dst}")
    if result["remaining_uv"]:
        print(f"  - ATENÇÃO: ainda existe um uv no PATH: {result['remaining_uv']}")
    elif not dry_run:
        print("  - Nenhum uv encontrado no PATH. Pronto para testar o iniciar-windows.bat desde [1/3].")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Reseta arquivos locais e instalação do uv criados após iniciar-windows.bat.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Raiz do repositório vagaxcore.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Mostra o que seria feito sem alterar nada.")
    parser.add_argument("--yes", "-y", action="store_true", help="Executa sem pedir confirmação.")
    parser.add_argument(
        "--restore-uv",
        action="store_true",
        help="Restaura os binários do uv movidos para bin-uv-backup.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    args = build_parser().parse_args(argv)
    home = Path.home()

    if args.restore_uv:
        restored = restore_uv_binaries(home, dry_run=args.dry_run)
        if not restored:
            print("Nenhum backup do uv encontrado para restaurar.")
            return 0
        verb = "Seriam restaurados" if args.dry_run else "Restaurados"
        print(f"{verb}:")
        for src, dst in restored:
            print(f"  {src} -> {dst}")
        return 0

    try:
        preview = reset_workspace(args.root, home=home, dry_run=True)
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    print("==================================================")
    print("  VagaXcore - Reset de teste (Windows)")
    print("==================================================")
    _print_summary(preview, dry_run=True)
    print()

    if args.dry_run:
        return 0

    if not args.yes:
        try:
            answer = input("Continuar? [S/n] ").strip().lower()
        except EOFError:
            answer = "n"
        if answer not in ("", "s", "sim", "y", "yes"):
            print("Operação cancelada.")
            return 0

    result = reset_workspace(args.root, home=home, dry_run=False)
    print()
    _print_summary(result, dry_run=False)
    return 1 if result.get("failed_paths") else 0


if __name__ == "__main__":
    raise SystemExit(main())
