"""Cross-platform scheduler generator and installer (systemd --user / Windows Task Scheduler)."""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape as xml_escape

from vagascore.core.platform_utils import atomic_write_text

UNIT_NAME = "vagascore-scout"
WINDOWS_TASK_NAME = "VagaScoreJobScout"
_TIME_RE = re.compile(r"^(?:[01]\d|2[0-3]):[0-5]\d$")


def _validate_time(run_time: str) -> str:
    cleaned = run_time.strip()
    if not _TIME_RE.match(cleaned):
        raise ValueError(f"Invalid time format {run_time!r}; expected HH:MM (24h)")
    return cleaned


def render_systemd_units(
    python_exe: str,
    data_dir: Path,
    run_time: str = "08:30",
) -> tuple[str, str]:
    """Render ``systemd --user`` service and persistent daily timer unit contents."""
    hhmm = _validate_time(run_time)
    resolved_data = str(Path(data_dir).resolve())
    service = (
        "[Unit]\n"
        "Description=VagaScore — Local-First Job Scout daily run\n"
        "After=network-online.target\n"
        "\n"
        "[Service]\n"
        "Type=oneshot\n"
        f'ExecStart="{python_exe}" -m vagascore.cli run --no-open --data-dir "{resolved_data}"\n'
        "TimeoutStartSec=30min\n"
        "Nice=10\n"
    )
    timer = (
        "[Unit]\n"
        "Description=VagaScore — Daily job scout timer\n"
        "\n"
        "[Timer]\n"
        f"OnCalendar=*-*-* {hhmm}:00\n"
        "Persistent=true\n"
        "AccuracySec=1min\n"
        "\n"
        "[Install]\n"
        "WantedBy=timers.target\n"
    )
    return service, timer


def render_windows_task_xml(
    python_exe: str,
    data_dir: Path,
    run_time: str = "08:30",
) -> str:
    """Render a Windows Task Scheduler XML definition with StartWhenAvailable=true."""
    hhmm = _validate_time(run_time)
    resolved_data = str(Path(data_dir).resolve())
    arguments = f'-m vagascore.cli run --no-open --data-dir "{resolved_data}"'
    return (
        '<?xml version="1.0" encoding="UTF-16"?>\n'
        '<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">\n'
        "  <RegistrationInfo>\n"
        "    <Description>VagaScore — Local-First Job Scout daily run</Description>\n"
        "  </RegistrationInfo>\n"
        "  <Triggers>\n"
        "    <CalendarTrigger>\n"
        f"      <StartBoundary>2026-01-01T{hhmm}:00</StartBoundary>\n"
        "      <Enabled>true</Enabled>\n"
        "      <ScheduleByDay>\n"
        "        <DaysInterval>1</DaysInterval>\n"
        "      </ScheduleByDay>\n"
        "    </CalendarTrigger>\n"
        "  </Triggers>\n"
        "  <Settings>\n"
        "    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>\n"
        "    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>\n"
        "    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>\n"
        "    <AllowHardTerminate>true</AllowHardTerminate>\n"
        "    <StartWhenAvailable>true</StartWhenAvailable>\n"
        "    <RunOnlyIfNetworkAvailable>true</RunOnlyIfNetworkAvailable>\n"
        "    <WakeToRun>false</WakeToRun>\n"
        "    <Enabled>true</Enabled>\n"
        "    <Hidden>false</Hidden>\n"
        "  </Settings>\n"
        "  <Actions Context=\"Author\">\n"
        "    <Exec>\n"
        f"      <Command>{xml_escape(python_exe)}</Command>\n"
        f"      <Arguments>{xml_escape(arguments)}</Arguments>\n"
        f"      <WorkingDirectory>{xml_escape(str(Path(data_dir).resolve().parent))}</WorkingDirectory>\n"
        "    </Exec>\n"
        "  </Actions>\n"
        "</Task>\n"
    )


def install_schedule(
    data_dir: Path,
    run_time: str = "08:30",
    *,
    dry_run: bool = False,
    platform_override: str | None = None,
    python_exe: str | None = None,
) -> dict[str, Any]:
    """Install or preview the daily schedule for the current OS."""
    plat = sys.platform if platform_override is None else platform_override
    py_exe = python_exe or sys.executable
    hhmm = _validate_time(run_time)

    if plat == "win32":
        xml_content = render_windows_task_xml(py_exe, data_dir, run_time=hhmm)
        result: dict[str, Any] = {
            "platform": "windows",
            "task_name": WINDOWS_TASK_NAME,
            "run_time": hhmm,
            "xml": xml_content,
            "installed": False,
        }
        if dry_run:
            return result
        schtasks = shutil.which("schtasks")
        if not schtasks:
            raise RuntimeError("schtasks executable not found on Windows")
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".xml", encoding="utf-16", delete=False
        ) as handle:
            handle.write(xml_content)
            xml_path = Path(handle.name)
        try:
            subprocess.run(  # noqa: S603
                [schtasks, "/Create", "/TN", WINDOWS_TASK_NAME, "/XML", str(xml_path), "/F"],
                check=True,
                capture_output=True,
                text=True,
            )
            result["installed"] = True
        finally:
            if xml_path.exists():
                xml_path.unlink()
        return result

    service_content, timer_content = render_systemd_units(py_exe, data_dir, run_time=hhmm)
    unit_dir = Path.home() / ".config" / "systemd" / "user"
    service_path = unit_dir / f"{UNIT_NAME}.service"
    timer_path = unit_dir / f"{UNIT_NAME}.timer"
    result = {
        "platform": "linux",
        "unit_name": UNIT_NAME,
        "run_time": hhmm,
        "service_path": str(service_path),
        "timer_path": str(timer_path),
        "service": service_content,
        "timer": timer_content,
        "installed": False,
    }
    if dry_run:
        return result
    systemctl = shutil.which("systemctl")
    if not systemctl:
        raise RuntimeError("systemctl not found; cannot install systemd --user timer")
    atomic_write_text(service_path, service_content)
    atomic_write_text(timer_path, timer_content)
    subprocess.run([systemctl, "--user", "daemon-reload"], check=True)  # noqa: S603
    subprocess.run([systemctl, "--user", "enable", "--now", f"{UNIT_NAME}.timer"], check=True)  # noqa: S603
    result["installed"] = True
    return result


def schedule_status(platform_override: str | None = None) -> dict[str, Any]:
    """Query status of the installed schedule without mutating system state."""
    plat = sys.platform if platform_override is None else platform_override
    if plat == "win32":
        schtasks = shutil.which("schtasks")
        if not schtasks:
            return {"platform": "windows", "available": False, "installed": False}
        proc = subprocess.run(  # noqa: S603
            [schtasks, "/Query", "/TN", WINDOWS_TASK_NAME],
            capture_output=True,
            text=True,
            check=False,
        )
        return {
            "platform": "windows",
            "available": True,
            "installed": proc.returncode == 0,
            "output": (proc.stdout or proc.stderr).strip(),
        }
    systemctl = shutil.which("systemctl")
    if not systemctl:
        return {"platform": "linux", "available": False, "installed": False}
    proc = subprocess.run(  # noqa: S603
        [systemctl, "--user", "is-enabled", f"{UNIT_NAME}.timer"],
        capture_output=True,
        text=True,
        check=False,
    )
    return {
        "platform": "linux",
        "available": True,
        "installed": proc.returncode == 0,
        "output": (proc.stdout or proc.stderr).strip(),
    }


def remove_schedule(platform_override: str | None = None) -> dict[str, Any]:
    """Disable and remove the installed daily schedule."""
    plat = sys.platform if platform_override is None else platform_override
    if plat == "win32":
        schtasks = shutil.which("schtasks")
        if not schtasks:
            raise RuntimeError("schtasks executable not found on Windows")
        subprocess.run(  # noqa: S603
            [schtasks, "/Delete", "/TN", WINDOWS_TASK_NAME, "/F"],
            check=False,
            capture_output=True,
            text=True,
        )
        return {"platform": "windows", "removed": True}
    unit_dir = Path.home() / ".config" / "systemd" / "user"
    systemctl = shutil.which("systemctl")
    if systemctl:
        subprocess.run(  # noqa: S603
            [systemctl, "--user", "disable", "--now", f"{UNIT_NAME}.timer"],
            check=False,
            capture_output=True,
            text=True,
        )
    for ext in (".service", ".timer"):
        path = unit_dir / f"{UNIT_NAME}{ext}"
        if path.exists():
            path.unlink()
    if systemctl:
        subprocess.run([systemctl, "--user", "daemon-reload"], check=False)  # noqa: S603
    return {"platform": "linux", "removed": True}
