"""Autonomous local-first Flask server for VagaXcore with hardened security defaults."""
from __future__ import annotations

import errno
import gzip
import hashlib
import hmac
import importlib.util
import ipaddress
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import requests
import yaml
from flask import Flask, Response, g, jsonify, redirect, render_template, request

from vagaxcore import __version__
from vagaxcore.core import (
    funnel_calibration,
    plugins,
    scheduler,
    schemas,
    source_health,
    update_check,
    updater,
)
from vagaxcore.core.applications import STATUSES, ApplicationStore
from vagaxcore.core.areas import (
    active_area,
    area_tracks,
    areas_for_pack,
    areas_of_roles,
    infer_selection,
    resolve_selection,
)
from vagaxcore.core.config import assemble_config, list_packs, load_config, load_pack, validate_config
from vagaxcore.core.platform_utils import atomic_write_text, open_path, respawn_self
from vagaxcore.core.storage import locked, read_json, write_json
from vagaxcore.onboarding import wizard
from vagaxcore.onboarding.cv_evidence import clean_evidence
from vagaxcore.onboarding.cv_parser import extract_cv_text, inspect_cv_across_packs, inspect_cv_file
from vagaxcore.onboarding.cv_rules import load_cv_rules
from vagaxcore.pipeline import (
    MANUAL_JOBS_FILE,
    MANUAL_SOURCE,
    build_market_context,
    build_vagas_default_filters,
    evaluate_single_job,
    group_shortcuts_by_platform,
    run_pipeline,
    safe_http_url,
    select_today_jobs,
)
from vagaxcore.scoring import fit_engine, proficiency

ACCESS_COOKIE = "vagaxcore_access"
ACCESS_DAYS = 90
KEY_RATE_LIMIT_MAX = 10
MAX_SKILLS = 300
RESTART_DELAY = 2.0  # Lets the page read the last status before the server restarts.
KEY_RATE_LIMIT_WINDOW = 600
_INTERNAL_NETS = (
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("::1/128"),
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("100.64.0.0/10"),  # Tailscale CGNAT
    ipaddress.ip_network("fc00::/7"),
)
_CSP = (
    "default-src 'self'; script-src 'self' 'nonce-{nonce}'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; font-src 'self'; connect-src 'self'; form-action 'self'; "
    "frame-ancestors 'self'; object-src 'none'; base-uri 'self'"
)
_PROXY_HEADERS = ("Cf-Connecting-Ip", "X-Forwarded-For", "X-Real-IP")
_DESKTOP_ONLY_PATHS = frozenset({
    "/api/open-config",
    "/api/schedule",
    "/api/run",
    "/api/run/status",
    "/api/update",
    "/api/update/status",
})
# Managing access from the computer itself, which in Docker reaches the app through the trusted gateway.
_ACCESS_ADMIN_PATHS = frozenset({"/api/access/status", "/api/access/pair", "/api/access/revoke"})
_PAIR_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
_PAIR_TTL_SECONDS = 300
_PAIR_MAX_ACTIVE = 5
# Wrong codes from all addresses together. Past this, every active code is dropped, so rotating
# spoofed proxy headers cannot get around the per-address limit.
_PAIR_GLOBAL_FAILURES = 20
_LOOPBACK_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})
PORT_ATTEMPTS = 20
PORT_RELEASE_SECONDS = 5.0  # After an update, the replaced process may take a moment to leave the port.
_ANY_PREFERENCE_TOKENS = frozenset({"tanto faz", "todas", "todos", "all", "any"})
_ALLOWED_MODALITIES = frozenset({"remoto", "hibrido", "presencial", ""})
_MAX_CV_UPLOAD_BYTES = 5 * 1024 * 1024


def _safe_cv_error_message(exc: ValueError) -> str:
    raw = " ".join(str(a) for a in exc.args).lower()
    if "senha" in raw:
        return "PDF protegido por senha. Exporte uma cópia sem senha para importar."
    if "corrompido" in raw or "inválido" in raw:
        return "PDF inválido ou corrompido. Exporte novamente o arquivo."
    if "não suportado" in raw:
        return "Formato não suportado. Use .pdf, .docx, .txt ou .md."
    return (
        "Não foi possível extrair texto deste arquivo. "
        "O VagaXcore não possui OCR integrado; para PDF escaneado ou protegido por senha, "
        "envie uma cópia com texto selecionável, .docx, .txt ou .md."
    )
_AFFIRMATIVE_OPTIONS = (
    {"key": "mulheres", "label": "Mulheres"},
    {"key": "pcd", "label": "PcD"},
    {"key": "negros", "label": "Pessoas negras"},
    {"key": "lgbtqia+", "label": "LGBTQIA+"},
    {"key": "50+", "label": "50+"},
)
_LEVEL_OPTIONS = (
    {"key": "internship", "label": "Estágio"},
    {"key": "trainee", "label": "Trainee"},
    {"key": "junior", "label": "Júnior"},
    {"key": "mid", "label": "Pleno"},
    {"key": "senior", "label": "Sênior"},
)
_MODALITY_OPTIONS = (
    {"key": "remoto", "label": "Remoto"},
    {"key": "hibrido", "label": "Híbrido"},
    {"key": "presencial", "label": "Presencial"},
)
_CONTRACT_OPTIONS = (
    {"key": "estagio", "label": "Estágio"},
    {"key": "trainee", "label": "Trainee"},
    {"key": "clt", "label": "CLT"},
    {"key": "pj", "label": "PJ"},
)
_SETUP_SOURCES = (
    ("gupy", "Gupy", "descrições completas, prazos e modalidade", None),
    ("solides", "Sólides", "busca por área e nível", None),
    ("quickin", "Quickin", "vagas via páginas de carreira", None),
    ("catho", "Catho", "busca por área e modalidade", None),
    ("linkedin_public", "LinkedIn público", "usa sua cidade e termos da área", None),
    ("programathor", "ProgramaThor", "exclusivo Tech", None),
    ("trampos", "Trampos.co", "forte em Design e Comunicação", None),
    ("meuhome", "MeuHome", "foco em remoto e híbrido", None),
    ("indeed", "Indeed BR", "usa cidade e termos", "requer extra boards"),
    ("glassdoor", "Glassdoor", "usa cidade e termos", "requer extra boards"),
)

_NO_KEY_PAGE = """<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>VagaXcore | Acesso restrito</title>
<style>body{font-family:system-ui,sans-serif;background:#0f1419;color:#f8fafc;display:grid;
place-items:center;min-height:100vh;margin:0;padding:24px;text-align:center}
main{max-width:420px;background:#171e29;border:1px solid #2e3b4e;border-radius:14px;padding:24px}
a{display:inline-block;margin-top:12px;padding:9px 16px;border-radius:8px;background:#14b8a6;color:#042f2e;text-decoration:none;font-weight:700}</style>
</head><body><main><h1>VagaXcore</h1>
<p>Este endereço exige autenticação local.</p>
<a href="/parear">Conectar com código de pareamento</a></main></body></html>"""


def _render_pair_page(error: str = "") -> str:
    err_html = ""
    if error:
        safe = str(error).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        err_html = f'<p class="err" role="alert">{safe}</p>'
    return (
        '<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta name="robots" content="noindex,nofollow"><title>VagaXcore | Conectar aparelho</title>'
        '<style>body{font-family:system-ui,sans-serif;background:#0f1419;color:#f8fafc;display:grid;'
        'place-items:center;min-height:100vh;margin:0;padding:24px;text-align:center}'
        'main{max-width:420px;width:100%;box-sizing:border-box;background:#171e29;border:1px solid #2e3b4e;'
        'border-radius:14px;padding:24px}h1{margin:0 0 8px;font-size:1.35rem}'
        'p{color:#94a3b8;font-size:0.92rem;line-height:1.45;margin:0 0 16px}'
        '.err{color:#fecaca;background:rgba(248,113,113,0.14);border:1px solid rgba(248,113,113,0.45);'
        'border-radius:8px;padding:8px 10px;margin-bottom:14px}'
        'form{display:flex;flex-direction:column;gap:10px}'
        'input{width:100%;box-sizing:border-box;padding:11px 12px;border-radius:8px;border:1px solid #2e3b4e;'
        'background:#0e151b;color:#f8fafc;font-size:1.1rem;text-align:center;letter-spacing:0.14em;'
        'font-family:ui-monospace,Consolas,monospace;text-transform:uppercase}'
        'button{padding:10px 16px;border-radius:8px;border:0;background:#14b8a6;color:#042f2e;'
        'font-size:0.95rem;font-weight:700;cursor:pointer}</style>'
        '</head><body><main><h1>Conectar aparelho</h1>'
        '<p>No computador, abra <strong>Configurar &gt; Sistema e coleta</strong> e gere um código de pareamento de uso único.</p>'
        f'{err_html}'
        '<form method="post" action="/parear">'
        '<label for="pair-code" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0)">Código de pareamento</label>'
        '<input id="pair-code" type="text" name="code" placeholder="XXXX-XXXX" maxlength="12" autocomplete="one-time-code" required>'
        '<button type="submit">Conectar este aparelho</button>'
        '</form></main></body></html>'
    )


def _pair_digest(code: str) -> str:
    """Only a hash of each pairing code is kept in memory (OWASP ASVS 2.7.5)."""
    return hashlib.sha256(code.encode("utf-8")).hexdigest()


def _normalize_pair_code(raw: str) -> str:
    cleaned = "".join(ch for ch in str(raw or "").upper() if ch.isalnum())
    if len(cleaned) == 8:
        return f"{cleaned[:4]}-{cleaned[4:]}"
    return cleaned


def _append_jsonl(path: Path, entry: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(entry, ensure_ascii=False) + "\n"
    with locked(path):
        existing = path.read_text(encoding="utf-8") if path.exists() else ""
        atomic_write_text(path, existing + line)


def _container_gateway() -> str:
    """IPv4 default gateway inside a Docker or Podman container, or "" elsewhere.

    With a published port, requests from the host computer reach the container from this address.
    Depending on how Docker forwards the port, so can requests from other devices, so the address
    alone does not prove who is asking: see ``_trusted_container_gateway``.
    """
    if not (Path("/.dockerenv").exists() or Path("/run/.containerenv").exists()):
        return ""
    try:
        lines = Path("/proc/net/route").read_text(encoding="utf-8").splitlines()[1:]
    except OSError:
        return ""
    for line in lines:
        fields = line.split()
        if len(fields) > 2 and fields[1] == "00000000":
            try:
                return str(ipaddress.IPv4Address(int(fields[2], 16).to_bytes(4, "little")))
            except ValueError:
                return ""
    return ""


def _trusted_container_gateway() -> str:
    """The gateway address when it may skip the access key, or "" when it may not.

    Only whoever publishes the port knows if it is limited to the host computer, so they say so with
    ``VAGAXCORE_TRUST_CONTAINER_GATEWAY=1``. ``docker-compose.yml`` sets it next to its 127.0.0.1 port.
    """
    if os.environ.get("VAGAXCORE_TRUST_CONTAINER_GATEWAY", "").strip().lower() not in ("1", "true", "yes", "on"):
        return ""
    return _container_gateway()


def _new_access_key(key_path: Path) -> str:
    key = secrets.token_urlsafe(24)
    key_path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(key_path, key + "\n")
    try:
        key_path.chmod(0o600)
    except OSError:
        pass
    return key


def _access_token(expires: int, key: str) -> str:
    sig = hmac.new(key.encode("utf-8"), str(expires).encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{expires}.{sig}"


def _safe_nav_href(raw: object) -> str:
    href = str(raw or "").strip()
    if href.startswith("/") and not href.startswith("//"):
        return href
    return safe_http_url(href)


def _safe_cv_filename(filename: str) -> str | None:
    """Map an uploaded resume filename to a constant temp filename (no user path data)."""
    lowered = str(filename or "").strip().lower()
    if lowered.endswith(".pdf"):
        return "resume.pdf"
    if lowered.endswith(".docx"):
        return "resume.docx"
    if lowered.endswith((".txt", ".md", ".markdown")):
        return "resume.txt"
    return None


def _build_manual_job_record(payload: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
    """Validate and normalize a manually supplied job posting."""
    if not isinstance(payload, dict):
        return None, "Payload inválido."
    title = str(payload.get("title") or "").strip()[:200]
    description = str(payload.get("description") or "").strip()[:25000]
    if not title or not description:
        return None, "Informe pelo menos o título e a descrição da vaga."
    company = str(payload.get("company") or "").strip()[:120]
    location = str(payload.get("location") or "").strip()[:120]
    modality_val = str(payload.get("modality") or "").strip().lower()
    if modality_val not in _ALLOWED_MODALITIES:
        return None, "Modalidade inválida."
    raw_url = str(payload.get("url") or "").strip()
    url = safe_http_url(raw_url) if raw_url else ""
    digest_src = f"{title.casefold()}|{company.casefold()}|{url or description[:120].casefold()}"
    job_id = "manual_" + hashlib.sha256(digest_src.encode("utf-8")).hexdigest()[:12]
    record: dict[str, Any] = {
        "id": job_id,
        "source": MANUAL_SOURCE,
        "title": title,
        "company": company,
        "location": location,
        "modality": modality_val,
        "description": description,
        "url": url,
        "apply_url": url,
        "posted_at": datetime.now().date().isoformat(),
    }
    return record, None


_ACRONYM_SKILL_TOKENS = frozenset({
    "ai", "api", "aws", "bi", "cd", "ci", "css", "dax", "dba", "dfir", "edr", "erp", "etl",
    "gcp", "grc", "html", "ia", "iam", "iot", "js", "kql", "llm", "mcp", "ml", "mlops",
    "nosql", "oci", "orm", "owasp", "pam", "qa", "rag", "rest", "rpa", "sast", "seo",
    "siem", "soc", "sql", "sre", "sso", "tdd", "tlpp", "ts", "ui", "ux", "vba", "vpn", "waf",
    "wcag", "xd", "xdr", "xml", "3d",
})
_SKILL_DISPLAY_OVERRIDES = {
    "ci/cd": "CI/CD",
    "ux/ui": "UX/UI",
    "ui/ux": "UI/UX",
    "node.js": "Node.js",
    "next.js": "Next.js",
    "nuxt.js": "Nuxt.js",
    "vue.js": "Vue.js",
    "postgresql": "PostgreSQL",
    "mysql": "MySQL",
    "mongodb": "MongoDB",
    "graphql": "GraphQL",
    "fastapi": "FastAPI",
    "typescript": "TypeScript",
    "javascript": "JavaScript",
    "github": "GitHub",
    "gitlab": "GitLab",
    "devops": "DevOps",
    "devsecops": "DevSecOps",
    "mlops": "MLOps",
    "appsec": "AppSec",
    "power bi": "Power BI",
    "powerpoint": "PowerPoint",
    "indesign": "InDesign",
    "wordpress": "WordPress",
    "webflow": "Webflow",
    "big data": "Big Data",
    "c#": "C#",
    "c/c++": "C/C++",
    ".net": ".NET",
}


def _pretty_skill_label(raw: str) -> str:
    cleaned = " ".join(str(raw or "").split())
    lowered = cleaned.casefold()
    if lowered in _SKILL_DISPLAY_OVERRIDES:
        return _SKILL_DISPLAY_OVERRIDES[lowered]
    if not cleaned:
        return ""
    if cleaned != cleaned.lower():
        return cleaned
    parts: list[str] = []
    for word in cleaned.split(" "):
        subparts = [
            sub.upper() if sub.lower() in _ACRONYM_SKILL_TOKENS else (sub if len(sub) <= 2 and sub.lower() in ("de", "do", "da", "e", "em") else sub.capitalize())
            for sub in word.split("/")
        ]
        parts.append("/".join(subparts))
    return " ".join(parts)


def _suggested_skills_for_pack(pack_data: dict[str, Any], default_tracks: list[str]) -> dict[str, list[str]]:
    keywords_map = pack_data.get("keywords") or {}

    def collect(tracks: list[str], limit: int = 12) -> list[str]:
        picked: list[str] = []
        seen: set[str] = set()
        for track in tracks:
            for kw in keywords_map.get(track) or []:
                label = _pretty_skill_label(str(kw))
                key = label.casefold()
                if label and key not in seen:
                    seen.add(key)
                    picked.append(label)
                    if len(picked) >= limit:
                        return picked
        return picked

    by_area: dict[str, list[str]] = {"_default": collect(default_tracks)}
    for area in areas_for_pack(pack_data):
        tracks = area_tracks(area)
        by_area[str(area.get("key") or "")] = collect(tracks)
    return by_area


def _resolve_known_pack(requested: object) -> str | None:
    """Resolve ``requested`` against known packs, returning the server-owned name."""
    candidate = str(requested or "tech-br").strip()
    for available in list_packs():
        if available == candidate:
            return available
    return None


def _read_yaml(path: Path) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def _json_object() -> dict[str, Any]:
    """The JSON object sent by the page; anything else (a list, a number) counts as empty."""
    payload = request.get_json(silent=True)
    return payload if isinstance(payload, dict) else {}


class _Recalculation:
    """Score saved jobs again, one at a time and never in the middle of a collection."""

    def __init__(self, data_dir: Path) -> None:
        self._data_dir = data_dir
        self._lock = threading.Lock()
        self._collecting = False
        self._pending = False
        self._applied = self._signature()

    @property
    def is_collecting(self) -> bool:
        with self._lock:
            return self._collecting

    def _signature(self) -> list[int]:
        paths = (self._data_dir / name for name in ("config.yml", "candidate_profile.yml"))
        return [path.stat().st_mtime_ns if path.exists() else 0 for path in paths]

    def _has_results(self) -> bool:
        output_dir = self._data_dir / "output"
        return (output_dir / "raw_jobs.json").exists() or bool(read_json(output_dir / "jobs.json", []))

    def run(self, *, only_if_changed: bool = False) -> bool:
        """Return whether the scores are already new; during a collection they wait for its end."""
        with self._lock:
            signature = self._signature()
            if only_if_changed and signature == self._applied:
                return False
            if self._collecting:
                self._pending = True
                return False
            self._applied = signature
            if only_if_changed and not self._has_results():
                return False  # Nothing to score: writing a date here would look like a finished collection.
            run_pipeline(self._data_dir, rerender=True, open_browser=False)
            return True

    @contextmanager
    def collection(self) -> Iterator[None]:
        with self._lock:
            self._collecting = True
            self._pending = False
        try:
            yield
        finally:
            with self._lock:
                self._collecting = False
                pending = self._pending
            if pending:
                try:
                    self.run()
                except Exception as exc:
                    print(f"[VagaXcore] erro ao recalcular: {type(exc).__name__}", file=sys.stderr, flush=True)


def create_app(
    data_dir: Path | str,
    *,
    auto_reload_templates: bool = True,
    allow_lan_ips: bool = False,
    extra_blueprints: list[Any] | None = None,
    extra_tabs: list[dict[str, str]] | None = None,
    include_entry_points: bool = True,
    restart_args: list[str] | None = None,
    recalculation: _Recalculation | None = None,
) -> Flask:
    """Create and configure a Flask application bound to ``data_dir``."""
    resolved_dir = Path(data_dir).resolve()
    output_dir = resolved_dir / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    web_root = Path(__file__).resolve().parent
    app = Flask(
        __name__,
        template_folder=str(web_root / "templates"),
        static_folder=str(web_root / "static"),
        static_url_path="/static",
    )
    app.jinja_env.autoescape = True
    app.config["TEMPLATES_AUTO_RELOAD"] = bool(auto_reload_templates)
    app.jinja_env.auto_reload = bool(auto_reload_templates)
    app.config["MAX_CONTENT_LENGTH"] = _MAX_CV_UPLOAD_BYTES

    def _csp_nonce() -> str:
        if "csp_nonce" not in g:
            g.csp_nonce = secrets.token_urlsafe(18)
        return str(g.csp_nonce)

    @app.context_processor
    def _inject_csp_nonce() -> dict[str, str]:
        return {"csp_nonce": _csp_nonce()}

    nav_extra_tabs: list[dict[str, str]] = []
    for tab in extra_tabs or []:
        if isinstance(tab, dict):
            href = _safe_nav_href(tab.get("href"))
            label = str(tab.get("label") or "").strip()
            tab_id = str(tab.get("id") or label.lower()).strip()
            if href and label:
                nav_extra_tabs.append({"id": tab_id, "label": label, "href": href})

    for bp_entry in extra_blueprints or []:
        if isinstance(bp_entry, tuple) and len(bp_entry) == 2:
            app.register_blueprint(bp_entry[0], url_prefix=bp_entry[1])
        else:
            app.register_blueprint(bp_entry)

    if include_entry_points:
        for ext in plugins.discover_web_extensions():
            bp = ext.get("blueprint")
            prefix = ext.get("url_prefix")
            if bp is not None:
                if prefix:
                    app.register_blueprint(bp, url_prefix=str(prefix))
                else:
                    app.register_blueprint(bp)
            tab = ext.get("tab")
            if isinstance(tab, dict):
                href = _safe_nav_href(tab.get("href"))
                label = str(tab.get("label") or "").strip()
                tab_id = str(tab.get("id") or label.lower()).strip()
                if href and label:
                    nav_extra_tabs.append({"id": tab_id, "label": label, "href": href})

    app_store = ApplicationStore(resolved_dir / "applications.json")
    notes_path = resolved_dir / "job_notes.json"
    dates_path = resolved_dir / "job_dates.json"
    modalities_path = resolved_dir / "job_modalities.json"
    manual_jobs_path = resolved_dir / MANUAL_JOBS_FILE
    feedback_path = resolved_dir / "rejection_feedback.json"
    activity_path = resolved_dir / "activity_log.jsonl"
    key_path = resolved_dir / ".access_key"
    jobs_path = output_dir / "jobs.json"
    details_path = output_dir / "job_details.json"
    dropped_path = output_dir / "dropped.json"
    health_path = output_dir / "source_health.json"
    status_path = output_dir / "search_status.json"
    history_path = resolved_dir / "history.jsonl"

    recalculation = recalculation or _Recalculation(resolved_dir)
    key_failures: dict[str, list[float]] = {}
    key_failures_lock = threading.Lock()
    pair_codes: dict[str, float] = {}  # sha256 of the code -> expiry
    pair_failures: list[float] = []
    pair_codes_lock = threading.Lock()
    # One lock for both states, so a collection and an update never start together.
    state_lock = threading.Lock()
    run_state: dict[str, Any] = {
        "run_id": 0,
        "running": False,
        "started_at": None,
        "finished_at": None,
        "ok": None,
        "kept": 0,
        "recommended": 0,
        "dropped": 0,
        "generated_at": None,
        "error": None,
    }

    update_state: dict[str, Any] = {"state": "idle", "error": None}

    def _cfg() -> dict[str, Any]:
        return load_config(resolved_dir)

    def _server_cfg() -> dict[str, Any]:
        try:
            return dict(_cfg().get("server") or {})
        except Exception:
            return {}

    def _is_loopback_peer() -> bool:
        return (request.remote_addr or "") in ("127.0.0.1", "::1")

    def _is_local_desktop() -> bool:
        return _is_loopback_peer() and not any(request.headers.get(h) for h in _PROXY_HEADERS)

    container_gateway = _trusted_container_gateway()

    def _is_container_host() -> bool:
        return bool(container_gateway) and (request.remote_addr or "") == container_gateway and not any(
            request.headers.get(h) for h in _PROXY_HEADERS
        )

    def _can_manage_access() -> bool:
        return _is_local_desktop() or _is_container_host()

    def _client_ip() -> str:
        if _is_loopback_peer():
            cf = (request.headers.get("Cf-Connecting-Ip") or "").strip()
            if cf:
                return cf
            xff = (request.headers.get("X-Forwarded-For") or "").strip()
            if xff:
                return xff.split(",")[-1].strip()
            xri = (request.headers.get("X-Real-IP") or "").strip()
            if xri:
                return xri
        return (request.remote_addr or "").strip()

    def _is_internal_ip(raw_ip: str) -> bool:
        try:
            ip = ipaddress.ip_address(raw_ip)
        except ValueError:
            return False
        return any(ip.version == net.version and ip in net for net in _INTERNAL_NETS)

    def _is_https_request() -> bool:
        if request.is_secure or request.headers.get("Cf-Connecting-Ip"):
            return True
        return _is_loopback_peer() and (request.headers.get("X-Forwarded-Proto") or "").lower() == "https"

    def _is_public_request() -> bool:
        if request.headers.get("Cf-Connecting-Ip"):
            return True
        return not _is_internal_ip(_client_ip())

    def _access_key() -> str:
        try:
            return key_path.read_text(encoding="utf-8").strip()
        except OSError:
            return ""

    def _has_valid_access(key: str) -> bool:
        cookie = request.cookies.get(ACCESS_COOKIE) or ""
        expires, _, _ = cookie.partition(".")
        if not expires.isdigit() or int(expires) < time.time():
            return False
        return hmac.compare_digest(cookie, _access_token(int(expires), key))

    def _too_many_failures(ip: str, now: float) -> bool:
        cutoff = now - KEY_RATE_LIMIT_WINDOW
        with key_failures_lock:
            for known in list(key_failures):
                key_failures[known] = [ts for ts in key_failures[known] if ts > cutoff]
                if not key_failures[known]:
                    del key_failures[known]
            return len(key_failures.get(ip, ())) >= KEY_RATE_LIMIT_MAX

    @app.before_request
    def _security_guard():
        scfg = _server_cfg()
        allowed_hosts = {str(h).lower() for h in (scfg.get("allowed_hosts") or []) if str(h).strip()}
        try:
            host = (urlparse(f"//{request.host}").hostname or "").lower()
        except ValueError:
            host = ""
        if allowed_hosts:
            host_ok = host in allowed_hosts or (_is_local_desktop() and host in _LOOPBACK_HOSTS)
        else:
            lan_enabled = bool(allow_lan_ips or scfg.get("allow_lan", False))
            host_ok = host in _LOOPBACK_HOSTS or (
                lan_enabled and not _is_public_request() and _is_internal_ip(host)
            )
        if not host_ok:
            if request.path.startswith("/api/"):
                return jsonify({"error": "Host não permitido."}), 403
            return "Acesso negado.", 403

        if scfg.get("internal_only") and (request.headers.get("Cf-Connecting-Ip") or not _is_internal_ip(_client_ip())):
            if request.path.startswith("/api/"):
                return jsonify({"error": "Acesso restrito à rede interna."}), 403
            return "Acesso restrito à rede interna.", 403

        if request.path in ("/robots.txt", "/health") or request.path.startswith("/static/"):
            return None

        if not _is_local_desktop() and request.path in _DESKTOP_ONLY_PATHS:
            return jsonify({"error": "Disponível apenas no computador local."}), 403
        if not _can_manage_access() and request.path in _ACCESS_ADMIN_PATHS:
            return jsonify({"error": "Disponível apenas no computador local."}), 403

        if request.method in ("POST", "PUT", "DELETE", "PATCH"):
            if (request.headers.get("Sec-Fetch-Site") or "").lower() in ("cross-site", "same-site"):
                return jsonify({"error": "Origem não permitida."}), 403
            origin = (request.headers.get("Origin") or "").strip()
            if origin:
                try:
                    origin_netloc = urlparse(origin).netloc.lower()
                except ValueError:
                    origin_netloc = ""
                if origin_netloc != (request.host or "").lower():
                    return jsonify({"error": "Origem não permitida."}), 403

        # The pairing page is how a device without the cookie gets one.
        if request.path == "/parear":
            return None

        # Another device on the same Wi-Fi could read the profile and the applications, so the key is
        # needed for anything but this computer unless the user turns it off (require_key_on_lan: false).
        require_key = bool(scfg.get("require_key_on_lan", True))
        needs_key = not (_is_local_desktop() or _is_container_host()) and (_is_public_request() or require_key)
        if not needs_key:
            return None

        key = _access_key()
        if not key:
            return "Acesso de outros aparelhos desativado: gere a chave no computador com `vxcore serve --new-key`.", 503
        if _has_valid_access(key):
            return None

        given = request.args.get("k", "")
        ip = _client_ip()
        now = time.time()
        if given:
            if _too_many_failures(ip, now):
                if request.path.startswith("/api/"):
                    return jsonify({"error": "Muitas tentativas. Aguarde alguns minutos."}), 429
                return "Muitas tentativas. Aguarde alguns minutos.", 429
            if request.path == "/" and hmac.compare_digest(given, key):
                with key_failures_lock:
                    key_failures.pop(ip, None)
                expires = int(now) + ACCESS_DAYS * 86400
                resp = redirect("/")
                resp.set_cookie(
                    ACCESS_COOKIE,
                    _access_token(expires, key),
                    max_age=ACCESS_DAYS * 86400,
                    httponly=True,
                    secure=_is_https_request(),
                    samesite="Lax",
                )
                resp.headers["Cache-Control"] = "no-store"
                return resp
            with key_failures_lock:
                key_failures.setdefault(ip, []).append(now)

        if request.path.startswith("/api/"):
            return jsonify({"error": "Abra o link completo com chave de acesso."}), 401
        return _NO_KEY_PAGE, 403

    @app.after_request
    def _security_headers(response: Response) -> Response:
        response.headers["X-Robots-Tag"] = "noindex, nofollow, noarchive"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        # Job descriptions come from third parties. If an escaping bug ever let markup through, the
        # browser would still refuse to run it: only our files and scripts carrying this response's
        # nonce may run. Inline style attributes stay allowed; they cannot run code.
        response.headers.setdefault("Content-Security-Policy", _CSP.format(nonce=_csp_nonce()))
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        if request.path.startswith("/api/"):
            response.headers.setdefault("Cache-Control", "no-store")
        if _is_https_request():
            response.headers.setdefault("Strict-Transport-Security", "max-age=31536000")
        return response

    @app.after_request
    def _gzip_response(response: Response) -> Response:
        kind = response.mimetype or ""
        if (
            response.status_code != 200
            or "gzip" not in request.headers.get("Accept-Encoding", "")
            or "Content-Encoding" in response.headers
            or kind not in ("text/html", "application/json")
        ):
            return response
        response.direct_passthrough = False
        data = response.get_data()
        if len(data) < 2048:
            return response
        response.set_data(gzip.compress(data, compresslevel=5))
        response.headers["Content-Encoding"] = "gzip"
        response.headers["Vary"] = "Accept-Encoding"
        return response

    def _load_jobs() -> list[dict[str, Any]]:
        return schemas.extract_jobs_list(read_json(jobs_path, []))

    def _load_status() -> dict[str, Any]:
        data = read_json(status_path, {})
        return data if isinstance(data, dict) else {}

    def _load_history() -> list[dict[str, Any]]:
        if not history_path.exists():
            return []
        rows = []
        for line in history_path.read_text(encoding="utf-8").splitlines():
            try:
                rows.append(json.loads(line))
            except ValueError:
                continue
        return rows[-30:]

    def _common_ctx(active_tab: str) -> dict[str, Any]:
        cfg = _cfg()
        jobs = _load_jobs()
        status = _load_status()
        health = source_health.load_source_health(health_path)
        return {
            "active_tab": active_tab,
            "app_version": __version__,
            "profile": cfg.get("profile", {}),
            "shortcuts": cfg.get("search_shortcuts", []),
            "shortcut_groups": group_shortcuts_by_platform(cfg.get("search_shortcuts")),
            "generated_at": status.get("generated_at", ""),
            "health": health,
            "seniority_mode": fit_engine.resolve_seniority_mode(cfg),
            "jobs_count": len(jobs),
            "extra_tabs": nav_extra_tabs,
        }

    def _area_notice() -> dict[str, Any] | None:
        """Offer an area to a profile saved before areas existed; the person decides."""
        cfg = _cfg()
        options = areas_for_pack(cfg)
        if not options or active_area(cfg):
            return None
        found = areas_of_roles(cfg)
        labels = [str(area["label"]) for area in found]
        return {
            "options": options,
            "suggested": found[0]["key"] if len(found) == 1 else "",
            "several": f"{', '.join(labels[:-1])} e {labels[-1]}" if len(labels) > 1 else "",
        }

    def _log_activity(entry: dict[str, Any]) -> None:
        now = datetime.now().astimezone().isoformat(timespec="seconds")
        _append_jsonl(activity_path, {**entry, "at": now})

    def _priority_evidence_for(job_id: str) -> dict[str, Any] | None:
        for job in _load_jobs():
            if str(job.get("id") or "") == job_id:
                return {
                    "score": job.get("score"),
                    "freshness_date": job.get("freshness_date"),
                    "publication_confidence": job.get("publication_confidence", "unverified"),
                    "source": job.get("source"),
                    "modality": job.get("modality"),
                }
        return None

    # ── HTML Pages ───────────────────────────────────────────────────────────

    @app.route("/robots.txt")
    def robots_txt():
        return "User-agent: *\nDisallow: /\n", 200, {"Content-Type": "text/plain"}

    @app.route("/health")
    def health_route():
        info = {"status": "ok", "app": "vagaxcore", "version": __version__}
        if _is_local_desktop():
            info["instance"] = _instance_id(resolved_dir)
        return jsonify(info)

    @app.route("/")
    def hoje_page():
        if not (resolved_dir / "config.yml").exists():
            return redirect("/configurar")
        jobs = _load_jobs()
        handled_ids = {
            jid
            for jid, rec in app_store.all().items()
            if str(rec.get("status") or "") in {"applied", "rejected", "archived"}
        }
        return render_template(
            "hoje.html.j2",
            **_common_ctx("hoje"),
            top_jobs=select_today_jobs(jobs, handled_ids=handled_ids, limit=30),
            recommended_count=sum(1 for j in jobs if j.get("is_recommended")),
            dated_count=sum(1 for j in jobs if j.get("freshness_date")),
            jobs_json=jobs[:200],
            is_local_desktop=_is_local_desktop(),
            area_notice=_area_notice(),
        )

    @app.route("/configurar")
    def configurar_page():
        first_run = not (resolved_dir / "config.yml").exists()
        cfg = _cfg()
        packs = list_packs() or ["tech-br"]
        default_pack = "tech-br" if "tech-br" in packs else packs[0]
        pack_name = str(cfg.get("pack") or default_pack).strip()
        if pack_name not in packs:
            pack_name = default_pack

        packs_meta: dict[str, dict[str, Any]] = {}
        loaded_packs: dict[str, dict[str, Any]] = {}
        for p_key in packs:
            try:
                p_data = load_pack(p_key)
            except (FileNotFoundError, ValueError):
                p_data = {}
            loaded_packs[p_key] = p_data
            default_tracks = wizard._default_tracks_for_pack(p_data)
            packs_meta[p_key] = {
                "label": str(p_data.get("label") or p_key),
                "areas": areas_for_pack(p_data),
                "tracks": [
                    {"key": str(t.get("key") or ""), "label": str(t.get("label") or t.get("key") or "")}
                    for t in (p_data.get("tracks") or [])
                    if isinstance(t, dict) and t.get("key")
                ],
                "default_tracks": default_tracks,
                "suggested_skills_by_area": _suggested_skills_for_pack(p_data, default_tracks),
                "default_disabled_sources": [
                    str(s).strip().lower()
                    for s in (p_data.get("default_disabled_sources") or [])
                    if str(s).strip()
                ],
            }
        pack = loaded_packs.get(pack_name, {})

        search_cfg = cfg.get("search") or {}
        loc_cfg = search_cfg.get("location_priority") or {}
        saved_modalities = [
            str(m).strip().lower()
            for m in (search_cfg.get("preferred_modalities") or [])
            if str(m).strip().lower() in ("remoto", "hibrido", "presencial")
        ]
        remote_only = saved_modalities == ["remoto"]
        region_cities = [str(c).strip() for c in (loc_cfg.get("region_cities") or []) if str(c).strip()]
        city_display = region_cities[0].title() if region_cities else ("" if remote_only else "São Paulo")
        metro_display = ", ".join(c.title() for c in region_cities[1:])
        state_code = str(loc_cfg.get("state_code") or ("" if remote_only else "SP")).upper()

        mode = fit_engine.resolve_seniority_mode(cfg)
        level_map = {"internship": "estagio", "mid": "pleno", "senior": "senior", "junior": "junior"}
        level_val = level_map.get(mode, "junior")
        saved_levels = [
            str(lv).strip().lower()
            for lv in ((cfg.get("profile") or {}).get("target_levels") or [])
            if str(lv).strip()
        ]
        if not saved_levels:
            saved_levels = ["junior", "trainee"]
        saved_contracts = [
            str(c).strip().lower()
            for c in (search_cfg.get("preferred_contracts") or [])
            if str(c).strip().lower() in ("estagio", "trainee", "clt", "pj")
        ]

        available_tracks = packs_meta[pack_name]["tracks"]
        saved_tracks = [str(t) for t in ((cfg.get("profile") or {}).get("selected_tracks") or []) if str(t)]
        if not saved_tracks:
            saved_tracks = list(packs_meta[pack_name]["default_tracks"])
        inferred_area, inferred_specialty = infer_selection(pack, saved_tracks)
        saved_identity = cfg.get("profile") or {}
        selected_area = str(saved_identity.get("selected_area") or inferred_area) if not first_run else ""
        selected_specialty = str(saved_identity.get("selected_specialty", inferred_specialty)) if not first_run else ""

        skills = [str(s).strip() for s in ((cfg.get("candidate") or {}).get("skills") or []) if str(s).strip()]
        pack_exclusions = {str(x).lower() for x in ((pack.get("search") or {}).get("exclude_title_terms") or [])}
        extra_exclusions = [
            str(x).strip()
            for x in (search_cfg.get("exclude_title_terms") or [])
            if str(x).strip() and str(x).strip().lower() not in pack_exclusions
        ]
        affirmative_groups = [str(g).strip().lower() for g in ((cfg.get("profile") or {}).get("affirmative_groups") or [])]

        has_jobspy = importlib.util.find_spec("jobspy") is not None
        pack_disabled = set(packs_meta[pack_name]["default_disabled_sources"])
        src_cfg = cfg.get("sources") or {}
        available_sources = []
        for key, label, hint, opt_note in _SETUP_SOURCES:
            default_enabled = (
                key in ("gupy", "solides", "catho", "linkedin_public", "programathor", "meuhome")
                or (has_jobspy and key in ("indeed", "glassdoor"))
            ) and key not in pack_disabled
            enabled = bool((src_cfg.get(key) or {}).get("enabled", default_enabled)) if not first_run else default_enabled
            note = None if (opt_note and has_jobspy) else opt_note
            available_sources.append({
                "key": key,
                "label": label,
                "hint": hint,
                "enabled": enabled,
                "optional_note": note,
            })

        form = {
            "pack": pack_name,
            "area": selected_area,
            "specialty": selected_specialty,
            "scope_suggested": bool(selected_area and not saved_identity.get("selected_area")),
            "display_name": "" if first_run else str((cfg.get("profile") or {}).get("display_name") or ""),
            "level": level_val,
            "target_levels": saved_levels,
            "preferred_modalities": saved_modalities,
            "preferred_contracts": saved_contracts,
            "strict_preferences": bool(search_cfg.get("strict_preferences", False)),
            "city": city_display,
            "state_code": state_code,
            "metro_cities": metro_display,
            "tracks": saved_tracks,
            "skills": ", ".join(skills),
            "evidence": clean_evidence((cfg.get("_candidate_profile") or {}).get("cv_evidence"), skills),
            "extra_exclusions": ", ".join(extra_exclusions),
            "affirmative_groups": affirmative_groups,
            "english_level": proficiency.normalize_english_level(saved_identity.get("english_level")),
            "excel_level": proficiency.normalize_excel_level(saved_identity.get("excel_level")),
        }
        schedule_info = scheduler.schedule_status(data_dir=resolved_dir)
        schedule_frequencies = [
            {"key": key, "label": label} for key, label in scheduler.FREQUENCIES.items()
        ]
        schedule_weekdays = [
            {"key": key, "label": meta["label"]} for key, meta in scheduler.WEEKDAYS.items()
        ]
        return render_template(
            "configurar.html.j2",
            **_common_ctx("configurar"),
            can_manage_access=_can_manage_access(),
            first_run=first_run,
            packs=packs,
            packs_meta=packs_meta,
            form=form,
            available_tracks=available_tracks,
            level_options=_LEVEL_OPTIONS,
            modality_options=_MODALITY_OPTIONS,
            contract_options=_CONTRACT_OPTIONS,
            affirmative_options=_AFFIRMATIVE_OPTIONS,
            english_options=proficiency.ENGLISH_OPTIONS,
            excel_options=proficiency.EXCEL_OPTIONS,
            transversal_chips=proficiency.TRANSVERSAL_SKILL_CHIPS,
            available_sources=available_sources,
            is_local_desktop=_is_local_desktop(),
            schedule_info=schedule_info,
            schedule_frequencies=schedule_frequencies,
            schedule_weekdays=schedule_weekdays,
            data_dir_path=str(resolved_dir),
        )

    @app.route("/vagas")
    def vagas_page():
        cfg = _cfg()
        jobs = _load_jobs()
        return render_template(
            "vagas.html.j2",
            **_common_ctx("vagas"),
            jobs=jobs,
            tracks=cfg.get("tracks") or [],
            sources=sorted({str(j.get("source") or "") for j in jobs if j.get("source")}),
            default_filters=build_vagas_default_filters(cfg),
            is_local_desktop=_is_local_desktop(),
        )

    @app.route("/candidaturas")
    def candidaturas_page():
        return render_template("candidaturas.html.j2", **_common_ctx("candidaturas"))

    @app.route("/guia-curriculo")
    def guia_curriculo_page():
        return render_template("guia_curriculo.html.j2", **_common_ctx("guia-curriculo"), rules=load_cv_rules())

    @app.route("/mercado")
    def mercado_page():
        cfg = _cfg()
        jobs = _load_jobs()
        dropped = read_json(dropped_path, [])
        if not isinstance(dropped, list):
            dropped = []
        ctx = _common_ctx("mercado")
        health_view = source_health.present_source_health(ctx["health"], dropped=dropped, config=cfg)
        market = build_market_context(jobs, dropped, cfg, history=_load_history())
        return render_template("mercado.html.j2", **ctx, market=market, health_view=health_view)

    # ── APIs ─────────────────────────────────────────────────────────────────

    @app.route("/api/jobs")
    def api_jobs():
        return jsonify(_load_jobs())

    @app.route("/api/job-details/<job_id>")
    def api_job_details(job_id: str):
        details = read_json(details_path, {})
        if not isinstance(details, dict) or job_id not in details:
            return jsonify({"error": "Vaga não encontrada"}), 404
        return jsonify({"id": job_id, "role_html": details[job_id]})

    @app.route("/api/dropped")
    def api_dropped():
        data = read_json(dropped_path, [])
        return jsonify(data if isinstance(data, list) else [])

    @app.route("/api/applications", methods=["GET"])
    def api_get_applications():
        return jsonify(app_store.all())

    @app.route("/api/applications/<job_id>", methods=["PUT"])
    def api_update_application(job_id: str):
        payload = _json_object()
        if payload.get("status") not in STATUSES:
            return jsonify({"error": "Status inválido"}), 400
        if "url" in payload:
            payload["url"] = safe_http_url(payload.get("url"))
        if payload.get("status") == "applied":
            evidence = _priority_evidence_for(job_id)
            if evidence:
                payload["priority_evidence"] = evidence
        try:
            record = app_store.update(job_id, payload)
        except ValueError:
            return jsonify({"error": "Dados de candidatura inválidos."}), 400
        _log_activity({
            "action": "status",
            "job_id": job_id,
            "status": record["status"],
            "priority_evidence": record.get("priority_evidence"),
        })
        return jsonify(record)

    @app.route("/api/applications/<job_id>", methods=["DELETE"])
    def api_delete_application(job_id: str):
        if not app_store.remove(job_id):
            return jsonify({"error": "Candidatura não encontrada."}), 404
        _log_activity({"action": "remove", "job_id": job_id})
        return jsonify({"deleted": job_id})

    @app.route("/api/notes", methods=["GET"])
    def api_get_notes():
        return jsonify(read_json(notes_path, {}))

    @app.route("/api/notes/<job_id>", methods=["PUT"])
    def api_put_note(job_id: str):
        payload = _json_object()
        note = str(payload.get("note") or "")[:10000]
        with locked(notes_path):
            data = read_json(notes_path, {})
            if not isinstance(data, dict):
                data = {}
            data[job_id] = note
            write_json(notes_path, data)
        return jsonify({"job_id": job_id, "note": note})

    @app.route("/api/dates", methods=["GET"])
    def api_get_dates():
        return jsonify(read_json(dates_path, {}))

    @app.route("/api/dates/<job_id>", methods=["PUT"])
    def api_put_date(job_id: str):
        payload = _json_object()
        date_val = str(payload.get("date") or "")[:32]
        with locked(dates_path):
            data = read_json(dates_path, {})
            if not isinstance(data, dict):
                data = {}
            data[job_id] = date_val
            write_json(dates_path, data)
        return jsonify({"job_id": job_id, "date": date_val})

    @app.route("/api/modalities", methods=["GET"])
    def api_get_modalities():
        return jsonify(read_json(modalities_path, {}))

    @app.route("/api/modalities/<job_id>", methods=["PUT"])
    def api_put_modality(job_id: str):
        payload = _json_object()
        mod = str(payload.get("modality") or "").strip().lower()
        if mod not in _ALLOWED_MODALITIES:
            return jsonify({"error": "Modalidade inválida"}), 400
        with locked(modalities_path):
            data = read_json(modalities_path, {})
            if not isinstance(data, dict):
                data = {}
            data[job_id] = mod
            write_json(modalities_path, data)
        return jsonify({"job_id": job_id, "modality": mod})

    @app.route("/api/modalities/<job_id>", methods=["DELETE"])
    def api_delete_modality(job_id: str):
        with locked(modalities_path):
            data = read_json(modalities_path, {})
            if isinstance(data, dict):
                data.pop(job_id, None)
                write_json(modalities_path, data)
        return jsonify({"deleted": job_id})

    @app.route("/api/feedback", methods=["GET"])
    def api_get_feedback():
        data = read_json(feedback_path, [])
        return jsonify(data if isinstance(data, list) else [])

    @app.route("/api/feedback", methods=["POST"])
    def api_post_feedback():
        payload = _json_object()
        job_id = str(payload.get("job_id") or "").strip()
        text = str(payload.get("feedback") or "").strip()[:5000]
        outcome = str(payload.get("outcome") or "rejected").strip()[:40]
        if not job_id or not text:
            return jsonify({"error": "job_id e feedback são obrigatórios"}), 400
        entry = {
            "job_id": job_id,
            "outcome": outcome,
            "feedback": text,
            "at": datetime.now().astimezone().isoformat(timespec="seconds"),
        }
        with locked(feedback_path):
            items = read_json(feedback_path, [])
            if not isinstance(items, list):
                items = []
            items.append(entry)
            write_json(feedback_path, items)
        return jsonify(entry), 201

    @app.route("/api/search-status")
    def api_search_status():
        return jsonify(_load_status())

    @app.route("/api/source-health")
    def api_source_health():
        return jsonify(source_health.load_source_health(health_path))

    @app.route("/api/funnel-calibration")
    def api_funnel_calibration():
        return jsonify(funnel_calibration.summarize(activity_path, resolved_dir / "applications.json"))

    @app.route("/api/activity")
    def api_activity():
        if not activity_path.exists():
            return jsonify([])
        rows = []
        for line in activity_path.read_text(encoding="utf-8").splitlines()[-100:]:
            try:
                rows.append(json.loads(line))
            except ValueError:
                continue
        return jsonify(rows)

    @app.route("/api/jobs/analyze", methods=["POST"])
    def api_jobs_analyze():
        if not (resolved_dir / "config.yml").exists():
            return jsonify({"error": "Salve suas preferências em Configurar antes de analisar vagas."}), 400
        record, err = _build_manual_job_record(_json_object())
        if err or record is None:
            return jsonify({"error": err or "Dados da vaga inválidos."}), 400
        scored = evaluate_single_job(record, _cfg())
        return jsonify({"ok": True, "job": scored})

    @app.route("/api/jobs/manual", methods=["POST"])
    def api_jobs_manual_save():
        if not (resolved_dir / "config.yml").exists():
            return jsonify({"error": "Salve suas preferências em Configurar antes de salvar vagas."}), 400
        payload = _json_object()
        record, err = _build_manual_job_record(payload)
        if err or record is None:
            return jsonify({"error": err or "Dados da vaga inválidos."}), 400

        with locked(manual_jobs_path):
            items = read_json(manual_jobs_path, [])
            if not isinstance(items, list):
                items = []
            items = [item for item in items if isinstance(item, dict) and item.get("id") != record["id"]]
            items.insert(0, record)
            write_json(manual_jobs_path, items[:500])

        if payload.get("add_to_kanban"):
            desired_status = str(payload.get("status") or "saved").strip().lower()
            if desired_status not in STATUSES:
                desired_status = "saved"
            try:
                app_store.update(
                    record["id"],
                    {
                        "status": desired_status,
                        "title": record["title"],
                        "company": record["company"],
                        "url": record["url"],
                        # Empty means "not informed": None keeps what an earlier save recorded.
                        "origin": str(payload.get("origin") or "").strip()[:40] or None,
                        "referred_by": str(payload.get("referred_by") or "").strip()[:120] or None,
                    },
                )
            except ValueError:
                pass

        rerendered = False
        try:
            rerendered = recalculation.run()
        except Exception:
            rerendered = False

        scored = evaluate_single_job(record, _cfg())
        return jsonify({"ok": True, "job": scored, "rerendered": rerendered}), 201

    @app.route("/api/jobs/manual/<job_id>", methods=["DELETE"])
    def api_jobs_manual_delete(job_id: str):
        with state_lock:
            if run_state["running"]:  # The collection already read this job and would write it back.
                return jsonify({"error": "Espere a busca de vagas terminar para excluir."}), 409
        with locked(manual_jobs_path):
            items = read_json(manual_jobs_path, [])
            items = items if isinstance(items, list) else []
            kept = [item for item in items if not (isinstance(item, dict) and item.get("id") == job_id)]
            if len(kept) == len(items):
                return jsonify({"error": "Vaga avulsa não encontrada."}), 404
            write_json(manual_jobs_path, kept)

        payload = request.get_json(silent=True)
        remove_application = isinstance(payload, dict) and payload.get("remove_application") is True
        application_removed = remove_application and app_store.remove(job_id)
        try:
            rerendered = recalculation.run()
        except Exception:
            rerendered = False
        return jsonify({"deleted": job_id, "application_removed": application_removed, "rerendered": rerendered})

    @app.route("/api/extract-text", methods=["POST"])
    def api_extract_text():
        uploaded = request.files.get("file") or request.files.get("cv")
        if uploaded is None or not uploaded.filename:
            return jsonify({"error": "Envie um arquivo (.pdf, .docx, .txt ou .md)."}), 400
        safe_filename = _safe_cv_filename(uploaded.filename)
        if safe_filename is None:
            return jsonify({"error": "Formato não suportado. Use .pdf, .docx, .txt ou .md."}), 400
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                safe_path = Path(tmpdir) / safe_filename
                uploaded.save(str(safe_path))
                text = extract_cv_text(safe_path)
        except ValueError as exc:
            return jsonify({"error": _safe_cv_error_message(exc)}), 400
        except OSError:
            return jsonify({"error": "Falha local ao ler o arquivo enviado."}), 400
        capped = text[:25000]
        return jsonify({"text": capped, "chars": len(capped)})

    @app.route("/api/setup/parse-cv", methods=["POST"])
    def api_setup_parse_cv():
        uploaded = request.files.get("cv")
        if uploaded is None or not uploaded.filename:
            return jsonify({"error": "Envie um arquivo de currículo (.pdf, .docx, .txt ou .md)."}), 400
        safe_filename = _safe_cv_filename(uploaded.filename)
        if safe_filename is None:
            return jsonify({"error": "Formato não suportado. Use .pdf, .docx, .txt ou .md."}), 400
        pack_name = _resolve_known_pack(request.form.get("pack"))
        if pack_name is None:
            return jsonify({"error": "Pack de área inválido."}), 400
        try:
            pack = load_pack(pack_name)
        except (FileNotFoundError, ValueError):
            return jsonify({"error": "Pack de área inválido."}), 400

        auto_pack = str(request.form.get("auto_pack") or "").strip().lower() in ("1", "true", "yes")
        resolved_pack = pack_name
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                safe_path = Path(tmpdir) / safe_filename
                uploaded.save(str(safe_path))
                if auto_pack:
                    loaded_packs: dict[str, dict[str, Any]] = {pack_name: pack}
                    for other_name in list_packs():
                        if other_name in loaded_packs:
                            continue
                        try:
                            loaded_packs[other_name] = load_pack(other_name)
                        except (FileNotFoundError, ValueError):
                            continue
                    inspected = inspect_cv_across_packs(safe_path, loaded_packs, pack_name)
                    resolved_pack = inspected["pack"]
                else:
                    inspected = inspect_cv_file(safe_path, pack)
        except ValueError as exc:
            return jsonify({"error": _safe_cv_error_message(exc)}), 400
        except OSError:
            return jsonify({"error": "Falha local ao ler o arquivo enviado."}), 400

        match = inspected["match"]
        audit = inspected["audit"]
        if not match.get("skills"):
            return jsonify({
                "error": "Nenhuma competência do pack foi reconhecida no texto do currículo. Preencha suas competências manualmente abaixo.",
                "audit": audit,
            }), 400

        return jsonify({
            "skills": match["skills"],
            "detected_pack": resolved_pack,
            "detected_area": match.get("detected_area", ""),
            "detected_specialty": match.get("detected_specialty", ""),
            "detected_level": match["detected_level"],
            "detected_tracks": match["detected_tracks"],
            "detected_english_level": match.get("detected_english_level", ""),
            "detected_excel_level": match.get("detected_excel_level", ""),
            "detected_display_name": match.get("detected_display_name", ""),
            "detected_city": match.get("detected_city", ""),
            "detected_state_code": match.get("detected_state_code", ""),
            "audit": audit,
            "evidence": inspected["evidence"],
        })

    @app.route("/api/setup", methods=["POST"])
    def api_setup_save():
        payload = _json_object()
        if not isinstance(payload, dict):
            return jsonify({"error": "Payload inválido."}), 400

        pack_name = _resolve_known_pack(payload.get("pack"))
        if pack_name is None:
            return jsonify({"error": "Pack de área não encontrado."}), 400
        try:
            pack = load_pack(pack_name)
        except (FileNotFoundError, ValueError):
            return jsonify({"error": "Pack de área não encontrado."}), 400

        level = str(payload.get("level") or "junior").strip().lower()
        raw_levels = payload.get("target_levels")
        target_levels = (
            [str(lv).strip().lower() for lv in raw_levels if str(lv).strip()][:5]
            if isinstance(raw_levels, list) and raw_levels
            else None
        )
        if not target_levels and level not in (
            "estagio", "estágio", "internship", "trainee", "junior", "júnior", "pleno", "mid", "senior", "sênior"
        ):
            return jsonify({"error": "Nível alvo inválido."}), 400
        preferred_modalities = (
            [str(m).strip().lower() for m in payload["preferred_modalities"] if str(m).strip()][:4]
            if isinstance(payload.get("preferred_modalities"), list)
            else []
        )
        if any(m not in wizard.MODALITY_PREF_MAP and m not in _ANY_PREFERENCE_TOKENS for m in preferred_modalities):
            return jsonify({"error": "Modalidade preferida inválida."}), 400
        preferred_contracts = (
            [str(c).strip().lower() for c in payload["preferred_contracts"] if str(c).strip()][:5]
            if isinstance(payload.get("preferred_contracts"), list)
            else []
        )
        if any(c not in wizard.CONTRACT_PREF_MAP and c not in _ANY_PREFERENCE_TOKENS for c in preferred_contracts):
            return jsonify({"error": "Tipo de contrato preferido inválido."}), 400
        strict_preferences = bool(payload.get("strict_preferences", False))

        remote_only = preferred_modalities == ["remoto"]
        display_name = str(payload.get("display_name") or "Candidato(a)").strip()[:120] or "Candidato(a)"
        raw_city = str(payload.get("city") or "").strip()[:80]
        raw_state = str(payload.get("state_code") or "").strip()[:4]
        city = raw_city if remote_only else (raw_city or "São Paulo")
        state_code = raw_state if remote_only else (raw_state or "SP")
        metro_cities = [str(c).strip()[:80] for c in (payload.get("metro_cities") or []) if str(c).strip()][:20]
        raw_tracks = [str(t).strip() for t in (payload.get("tracks") or []) if str(t).strip()][:12]
        valid_track_keys = {
            str(t.get("key") or "").strip().lower()
            for t in (pack.get("tracks") or [])
            if isinstance(t, dict) and t.get("key")
        }
        area_key = str(payload.get("area") or "").strip()
        specialty_key = str(payload.get("specialty") or "").strip()
        if area_key or specialty_key:
            try:
                chosen_area, preferred = resolve_selection(pack, area_key, specialty_key)
            except ValueError:
                return jsonify({"error": "Escolha uma área e, se quiser, uma especialidade que faça parte dela."}), 400
            tracks = list(preferred["tracks"]) if preferred else area_tracks(chosen_area)
        elif raw_tracks:
            tracks = wizard._normalize_tracks(raw_tracks)
            invalid_tracks = [t for t in tracks if t not in valid_track_keys]
            if invalid_tracks:
                return jsonify({"error": "Trilha inválida para o pack selecionado."}), 400
        else:
            tracks = wizard._default_tracks_for_pack(pack)
        skills = list(dict.fromkeys(str(s).strip()[:80] for s in (payload.get("skills") or []) if str(s).strip()))
        if len(skills) > MAX_SKILLS:
            return jsonify({"error": f"São {len(skills)} competências; o limite é {MAX_SKILLS}. Remova algumas."}), 400
        extra_exclusions = [str(e).strip()[:80] for e in (payload.get("extra_exclusions") or []) if str(e).strip()][:40]
        affirmative_groups = [str(a).strip().lower()[:30] for a in (payload.get("affirmative_groups") or []) if str(a).strip()][:10]
        try:
            english_level = proficiency.normalize_english_level(payload.get("english_level"), strict=True)
            excel_level = proficiency.normalize_excel_level(payload.get("excel_level"), strict=True)
        except ValueError:
            return jsonify({"error": "Nível de inglês ou Excel inválido."}), 400

        first_run = not (resolved_dir / "config.yml").exists()
        existing_cfg = _cfg() if not first_run else {}
        existing_profile = existing_cfg.get("_candidate_profile") if isinstance(existing_cfg.get("_candidate_profile"), dict) else {}
        existing_server = dict(existing_cfg.get("server") or {}) if not first_run else {}

        cv_match = {"skills": skills, "detected_tracks": tracks, "concepts": {}} if skills else None
        try:
            config, profile = wizard.build_initial_files(
                pack_name=pack_name,
                pack=pack,
                display_name=display_name,
                level=level,
                target_levels=target_levels,
                preferred_modalities=preferred_modalities,
                preferred_contracts=preferred_contracts,
                strict_preferences=strict_preferences,
                city=city,
                state_code=state_code,
                metro_cities=metro_cities,
                tracks=tracks,
                area=area_key,
                specialty=specialty_key,
                extra_exclusions=extra_exclusions,
                affirmative_groups=affirmative_groups,
                english_level=english_level,
                excel_level=excel_level,
                cv_match=cv_match,
                port=int(existing_server.get("port", 7433)),
            )
        except ValueError:
            return jsonify({"error": "Dados de configuração inválidos. Revise nível, trilhas e competências."}), 400

        config["profile"]["selected_tracks"] = tracks
        if existing_server:
            config["server"] = {**config.get("server", {}), **existing_server}

        if isinstance(payload.get("enabled_sources"), list):
            enabled_set = {str(s).strip().lower() for s in payload["enabled_sources"] if str(s).strip()}
            for src_key, src_opts in (config.get("sources") or {}).items():
                if isinstance(src_opts, dict):
                    src_opts["enabled"] = src_key.lower() in enabled_set

        if not first_run:
            wizard.keep_manual_settings(
                config, _read_yaml(resolved_dir / "config.yml"),
                sources_chosen=isinstance(payload.get("enabled_sources"), list),
            )

        # Preserve manual skill_bridges / concepts when updating an existing profile.
        if existing_profile:
            old_cand = existing_profile.get("candidate") or {}
            if isinstance(old_cand, dict):
                if old_cand.get("skill_bridges"):
                    profile["candidate"]["skill_bridges"] = old_cand["skill_bridges"]
                if old_cand.get("enterprise_gaps"):
                    profile["candidate"]["enterprise_gaps"] = old_cand["enterprise_gaps"]
                if old_cand.get("semantic_role_concepts"):
                    profile["candidate"]["semantic_role_concepts"] = old_cand["semantic_role_concepts"]
            if existing_profile.get("concepts"):
                profile["concepts"] = existing_profile["concepts"]
        # A request without the field, from an older page, keeps what was confirmed before.
        evidence = clean_evidence(payload.get("evidence", existing_profile.get("cv_evidence")), skills)
        if evidence:
            profile["cv_evidence"] = evidence

        # Validate the assembled config BEFORE writing anything to disk.
        try:
            assembled = assemble_config(config, profile, data_dir=resolved_dir, pack_data=pack)
        except ValueError:
            return jsonify({"error": "Configuração inválida. Nenhum arquivo foi alterado."}), 400
        errors = validate_config(assembled)
        if errors:
            return jsonify({"error": "Configuração inválida. Nenhum arquivo foi alterado."}), 400

        config_path = resolved_dir / "config.yml"
        profile_path = resolved_dir / "candidate_profile.yml"
        atomic_write_text(config_path, yaml.safe_dump(config, allow_unicode=True, sort_keys=False))
        atomic_write_text(profile_path, yaml.safe_dump(profile, allow_unicode=True, sort_keys=False))

        rerendered = False
        if _load_jobs() or (output_dir / "raw_jobs.json").exists():
            try:
                rerendered = recalculation.run()
            except Exception:
                rerendered = False

        return jsonify({
            "ok": True,
            "first_run": first_run,
            "skills_count": len(profile["candidate"]["skills"]),
            "rerendered": rerendered,
        })

    @app.route("/api/profile-area", methods=["POST"])
    def api_profile_area():
        """Move a profile saved before areas existed to the area the person chose."""
        payload = _json_object()
        config_path = resolved_dir / "config.yml"
        if not isinstance(payload, dict) or not config_path.exists():
            return jsonify({"error": "Escolha uma área."}), 400
        try:
            area, _ = resolve_selection(_cfg(), str(payload.get("area") or ""))
        except ValueError:
            return jsonify({"error": "Escolha uma área da lista."}), 400
        config = _read_yaml(config_path)
        config["profile"] = {
            **(config.get("profile") or {}),
            "selected_area": area["key"], "selected_specialty": "", "selected_tracks": area_tracks(area),
        }
        updater.backup_data(resolved_dir, label="antes-da-area")
        atomic_write_text(config_path, yaml.safe_dump(config, allow_unicode=True, sort_keys=False))
        try:
            rerendered = bool((_load_jobs() or (output_dir / "raw_jobs.json").exists()) and recalculation.run())
        except Exception:
            rerendered = False
        return jsonify({"ok": True, "rerendered": rerendered})

    @app.route("/api/update-check", methods=["GET"])
    def api_update_check():
        force = request.args.get("force") == "1" and _is_local_desktop()
        try:
            cfg = _cfg()
        except Exception:
            cfg = {}
        info = update_check.check_for_update(resolved_dir, config=cfg, force=force, ignore_opt_out=force)
        can_update = bool(info.get("can_update") and restart_args and _is_local_desktop())
        return jsonify({**info, "can_update": can_update})

    @app.route("/api/update/status", methods=["GET"])
    def api_update_status():
        with state_lock:
            return jsonify({**update_state, "version": __version__, "last_result": updater.last_result(resolved_dir)})

    @app.route("/api/update", methods=["POST"])
    def api_update_start():
        if not restart_args or not updater.detect_install().can_apply:
            return jsonify({"error": f"Atualize pelo terminal: {updater.detect_install().command}"}), 400
        with state_lock:
            if run_state["running"]:
                return jsonify({"error": "Espere a coleta de vagas terminar antes de atualizar."}), 409
            if update_state["state"] in ("preparing", "restarting"):
                return jsonify({"error": "A atualização já está em andamento."}), 409
            update_state.update({"state": "preparing", "error": None})

        def _worker() -> None:
            try:
                job = updater.prepare_update(resolved_dir)
                with state_lock:
                    update_state["state"] = "restarting"
                time.sleep(RESTART_DELAY)
                updater.hand_over(job, restart_args)
            except Exception as exc:
                print(f"[VagaXcore] erro na atualização: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
                expected = isinstance(exc, updater.UpdateError)
                with state_lock:
                    update_state.update({
                        "state": "error",
                        "error": str(exc) if expected else "Falha ao atualizar. Nada foi alterado; veja o terminal.",
                    })

        threading.Thread(target=_worker, daemon=True).start()
        return jsonify({"ok": True}), 202

    @app.route("/api/schedule", methods=["GET"])
    def api_schedule_status():
        return jsonify({
            **scheduler.schedule_status(data_dir=resolved_dir),
            "is_local_desktop": _is_local_desktop(),
        })

    @app.route("/api/schedule", methods=["POST"])
    def api_schedule_install():
        payload = _json_object()
        if not isinstance(payload, dict):
            return jsonify({"error": "Payload inválido."}), 400
        frequency = str(payload.get("frequency") or "daily").strip().lower()
        run_time = str(payload.get("run_time") or "08:30").strip()
        weekday = str(payload.get("weekday") or "mon").strip().lower()
        dry_run = bool(payload.get("dry_run", False))
        try:
            result = scheduler.install_schedule(
                resolved_dir,
                run_time=run_time,
                frequency=frequency,
                weekday=weekday,
                dry_run=dry_run,
            )
        except ValueError:
            return jsonify({"error": "Frequência, horário ou dia da semana inválido."}), 400
        except (RuntimeError, OSError, subprocess.CalledProcessError):
            return jsonify({"error": "Não foi possível configurar o agendamento neste sistema."}), 500
        preview = (
            result.get("xml") or result.get("plist")
            if result.get("platform") in ("windows", "macos")
            else f"--- service ---\n{result.get('service', '')}\n--- timer ---\n{result.get('timer', '')}"
        )
        return jsonify({
            "ok": True,
            "platform": result["platform"],
            "frequency": result["frequency"],
            "run_time": result["run_time"],
            "weekday": result["weekday"],
            "installed": result["installed"],
            "dry_run": dry_run,
            "host_command": result["host_command"],
            "preview": preview,
        })

    @app.route("/api/schedule", methods=["DELETE"])
    def api_schedule_remove():
        try:
            result = scheduler.remove_schedule(data_dir=resolved_dir)
        except (RuntimeError, OSError, subprocess.CalledProcessError):
            return jsonify({"error": "Não foi possível remover o agendamento neste sistema."}), 500
        return jsonify({"ok": True, **result})

    @app.route("/api/run/status", methods=["GET"])
    def api_run_status():
        with state_lock:
            return jsonify(dict(run_state))

    @app.route("/api/run", methods=["POST"])
    def api_run_start():
        if not (resolved_dir / "config.yml").exists():
            return jsonify({"error": "Salve suas preferências em Configurar antes de coletar vagas."}), 400
        with state_lock:
            if run_state["running"]:
                return jsonify({"error": "Uma coleta já está em andamento.", **dict(run_state)}), 409
            if update_state["state"] in ("preparing", "restarting"):
                return jsonify({"error": "Espere a atualização terminar."}), 400
            run_state.update({
                "run_id": int(run_state.get("run_id") or 0) + 1,
                "running": True,
                "started_at": datetime.now().isoformat(timespec="seconds"),
                "finished_at": None,
                "ok": None,
                "kept": 0,
                "recommended": 0,
                "dropped": 0,
                "error": None,
            })
            snapshot = dict(run_state)

        def _worker() -> None:
            try:
                with recalculation.collection():
                    status = run_pipeline(resolved_dir, open_browser=False)
                with state_lock:
                    run_state.update({
                        "running": False,
                        "finished_at": datetime.now().isoformat(timespec="seconds"),
                        "ok": True,
                        "kept": int(status.get("kept") or 0),
                        "recommended": int(status.get("recommended") or 0),
                        "dropped": int(status.get("dropped") or 0),
                        "generated_at": status.get("generated_at"),
                        "error": None,
                    })
            except Exception as exc:
                print(f"[VagaXcore] erro na coleta: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
                with state_lock:
                    run_state.update({
                        "running": False,
                        "finished_at": datetime.now().isoformat(timespec="seconds"),
                        "ok": False,
                        "error": "Falha ao executar a coleta. Verifique o terminal para detalhes.",
                    })

        threading.Thread(target=_worker, daemon=True).start()
        return jsonify({"ok": True, "started": True, **snapshot}), 202

    def _issue_pair_code() -> tuple[str, int]:
        now = time.time()
        with pair_codes_lock:
            for existing, exp in list(pair_codes.items()):
                if exp <= now:
                    del pair_codes[existing]
            while len(pair_codes) >= _PAIR_MAX_ACTIVE:
                oldest = min(pair_codes, key=pair_codes.get)  # type: ignore[arg-type]
                del pair_codes[oldest]
            chars = "".join(secrets.choice(_PAIR_ALPHABET) for _ in range(8))
            code = f"{chars[:4]}-{chars[4:]}"
            pair_codes[_pair_digest(code)] = now + _PAIR_TTL_SECONDS
        return code, _PAIR_TTL_SECONDS

    def _consume_pair_code(raw: str, now: float) -> bool:
        candidate = _pair_digest(_normalize_pair_code(raw))
        matched: str | None = None
        with pair_codes_lock:
            for existing, exp in list(pair_codes.items()):
                if exp <= now:
                    del pair_codes[existing]
                    continue
                if hmac.compare_digest(candidate, existing):
                    matched = existing
            if matched is not None:
                pair_codes.pop(matched, None)
                return True
            pair_failures[:] = [ts for ts in pair_failures if ts > now - KEY_RATE_LIMIT_WINDOW]
            pair_failures.append(now)
            if len(pair_failures) >= _PAIR_GLOBAL_FAILURES:
                pair_codes.clear()
                pair_failures.clear()
        return False

    @app.route("/parear", methods=["GET", "POST"])
    def pair_device():
        if request.method == "GET":
            resp = app.response_class(_render_pair_page(), mimetype="text/html")
            resp.headers["Cache-Control"] = "no-store"
            return resp
        ip = _client_ip()
        now = time.time()
        is_json = request.is_json
        if _too_many_failures(ip, now):
            if is_json:
                return jsonify({"error": "Muitas tentativas. Aguarde alguns minutos."}), 429
            resp = app.response_class(_render_pair_page("Muitas tentativas. Aguarde alguns minutos."), status=429, mimetype="text/html")
            resp.headers["Cache-Control"] = "no-store"
            return resp
        key = _access_key()
        if not key:
            msg = "Acesso de outros aparelhos desativado: gere a chave no computador."
            if is_json:
                return jsonify({"error": msg}), 503
            resp = app.response_class(_render_pair_page(msg), status=503, mimetype="text/html")
            resp.headers["Cache-Control"] = "no-store"
            return resp
        payload = request.get_json(silent=True) if is_json else request.form
        raw_code = payload.get("code", "") if isinstance(payload, Mapping) else ""
        if _consume_pair_code(str(raw_code), now):
            with key_failures_lock:
                key_failures.pop(ip, None)
            expires = int(now) + ACCESS_DAYS * 86400
            resp = jsonify({"ok": True}) if is_json else redirect("/")
            resp.set_cookie(
                ACCESS_COOKIE,
                _access_token(expires, key),
                max_age=ACCESS_DAYS * 86400,
                httponly=True,
                secure=_is_https_request(),
                samesite="Lax",
            )
            resp.headers["Cache-Control"] = "no-store"
            return resp
        with key_failures_lock:
            key_failures.setdefault(ip, []).append(now)
        if is_json:
            return jsonify({"error": "Código inválido ou expirado."}), 403
        resp = app.response_class(_render_pair_page("Código inválido ou expirado."), status=403, mimetype="text/html")
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.route("/api/access/status", methods=["GET"])
    def api_access_status():
        scfg = _server_cfg()
        allowed_hosts = [str(h).strip() for h in (scfg.get("allowed_hosts") or []) if str(h).strip()]
        allow_lan = bool(allow_lan_ips or scfg.get("allow_lan", False))
        resp = jsonify({
            "require_key_on_lan": bool(scfg.get("require_key_on_lan", True)),
            "allow_lan": allow_lan,
            "allowed_hosts": allowed_hosts,
            "has_key": bool(_access_key()),
            "pair_path": "/parear",
            "remote_enabled": bool(allow_lan or allowed_hosts),
        })
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.route("/api/access/revoke", methods=["POST"])
    def api_access_revoke():
        """Disconnect every other device: a new key invalidates all access cookies and codes."""
        _new_access_key(key_path)
        with pair_codes_lock:
            pair_codes.clear()
            pair_failures.clear()
        resp = jsonify({"ok": True})
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.route("/api/access/pair", methods=["POST"])
    def api_access_pair():
        if not _access_key():
            _new_access_key(key_path)
        code, ttl = _issue_pair_code()
        resp = jsonify({"code": code, "expires_in": ttl, "pair_path": "/parear"})
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.route("/api/open-config", methods=["POST"])
    def api_open_config():
        opened = open_path(resolved_dir / "config.yml")
        return jsonify({"opened": opened})

    return app


def _py_mtimes(package_root: Path) -> dict[Path, float]:
    mtimes: dict[Path, float] = {}
    for py_file in sorted(package_root.rglob("*.py")):
        try:
            mtimes[py_file] = py_file.stat().st_mtime
        except OSError:
            continue
    return mtimes


def _code_is_valid(package_root: Path) -> bool:
    """Whether every module parses, which is not the case in the middle of a merge or a save."""
    try:
        for path in package_root.rglob("*.py"):
            compile(path.read_text(encoding="utf-8"), str(path), "exec", dont_inherit=True)
    except (OSError, SyntaxError, ValueError):
        return False
    return True


def _watch_for_changes(recalculation: _Recalculation, server_args: list[str], interval: float = 2.0) -> None:
    """Pure-Python cross-platform watcher that reloads the server or rerenders outputs."""
    package_root = Path(__file__).resolve().parents[1]
    code_mtime = _py_mtimes(package_root)

    while True:
        time.sleep(interval)
        if not getattr(recalculation, "is_collecting", False) and _py_mtimes(package_root) != code_mtime and _code_is_valid(package_root):
            reload_code = os.environ.get("VAGAXCORE_RELOAD_EXIT_CODE")
            if reload_code and reload_code.isdigit():
                os._exit(int(reload_code))
            if os.environ.get("VAGAXCORE_SUPERVISED"):
                os._exit(0)
            respawn_self(server_args, delay=1.0)
        try:
            recalculation.run(only_if_changed=True)
        except Exception as exc:
            print(f"[VagaXcore] erro ao atualizar relatório: {type(exc).__name__}", flush=True)


def _instance_id(data_dir: Path) -> str:
    """Tell two copies of the app apart without revealing where the data is."""
    return hashlib.sha256(str(data_dir.resolve()).encode("utf-8")).hexdigest()[:16]


def _local_address(host: str) -> str:
    return "127.0.0.1" if host in ("0.0.0.0", "::", "localhost") else host  # noqa: S104


def _local_url(host: str, port: int) -> str:
    address = _local_address(host)
    return f"http://{f'[{address}]' if ':' in address else address}:{port}"


def _port_is_busy(host: str, port: int) -> bool:
    """Whether something already answers on the port, or the system refuses it for being in use."""
    try:
        with socket.create_connection((_local_address(host), port), timeout=0.5) as probe:
            # The system may pick this same port for the probe, which then connects to itself.
            if probe.getsockname() != probe.getpeername():
                return True
    except OSError:
        pass
    with socket.socket(socket.AF_INET6 if ":" in host else socket.AF_INET) as probe:
        if os.name != "nt":
            # On Windows this option would let two programs share the port.
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            probe.bind((host, port))
        except OSError as error:
            return error.errno == errno.EADDRINUSE
    return False


def _next_free_port(host: str, port: int) -> int | None:
    candidates = range(port + 1, min(port + PORT_ATTEMPTS, 65535) + 1)
    return next((candidate for candidate in candidates if not _port_is_busy(host, candidate)), None)


def _is_this_app(host: str, port: int, data_dir: Path) -> bool:
    """Whether the program on the port is this same copy of VagaXcore, using the same data."""
    try:
        with requests.Session() as session:
            session.trust_env = False
            answer = session.get(f"{_local_url(host, port)}/health", timeout=2, allow_redirects=False)
            info = answer.json()
    except (requests.RequestException, ValueError):
        return False
    return isinstance(info, dict) and info.get("instance") == _instance_id(data_dir)


def _choose_port(host: str, port: int, data_dir: Path, *, fixed: bool) -> tuple[int, bool]:
    """The port of the app, and whether this same copy is already open there."""
    deadline = time.monotonic() + (PORT_RELEASE_SECONDS if fixed else 0)
    while busy := _port_is_busy(host, port):
        if time.monotonic() >= deadline:
            break
        time.sleep(0.2)
    if not busy:
        return port, False
    if _is_this_app(host, port, data_dir):
        return port, True
    if fixed:
        raise SystemExit(f"A porta {port} já está em uso por outro programa. Feche esse programa ou escolha outra porta com --port.")
    free = _next_free_port(host, port)
    # An earlier start may have had to move too. Two copies must not write to the same data.
    for candidate in range(port + 1, free or port + PORT_ATTEMPTS + 1):
        if _is_this_app(host, candidate, data_dir):
            return candidate, True
    if free is None:
        raise SystemExit(f"As portas de {port} a {port + PORT_ATTEMPTS} já estão em uso. Escolha outra com --port.")
    print(f"[VagaXcore] A porta {port} já está em uso por outro programa. Usando a porta {free}.")
    return free, False


def _open_browser_when_ready(host: str, port: int, *, timeout: float = 120.0) -> None:
    """Open the page only after the server answers, on the port it really uses."""
    address = _local_address(host)
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with socket.create_connection((address, port), timeout=1):
                break
        except OSError:
            time.sleep(0.2)
    else:
        return
    webbrowser.open(_local_url(host, port))


def run_server(
    data_dir: Path,
    *,
    host: str | None = None,
    port: int | None = None,
    reload_watch: bool = True,
    new_key: bool = False,
) -> None:
    """Launch the local VagaXcore Flask server."""
    resolved = Path(data_dir).resolve()
    if new_key:
        key = _new_access_key(resolved / ".access_key")
        print(f"Chave nova gravada em {resolved / '.access_key'}")
        print(f"Use o parâmetro: ?k={key}")
        return

    cfg = load_config(resolved)
    scfg = cfg.get("server") or {}
    bind_host = host or str(scfg.get("host") or "127.0.0.1")
    wanted_port = int(port or scfg.get("port") or 7433)
    # Set by the launchers. Removed here so a restart after an update does not open another tab.
    open_browser = bool(os.environ.pop("VAGAXCORE_OPEN_BROWSER", ""))
    bind_port, already_open = _choose_port(bind_host, wanted_port, resolved, fixed=port is not None)
    if already_open:
        print(f"[VagaXcore] O VagaXcore já está aberto em {_local_url(bind_host, bind_port)}")
        if open_browser:
            webbrowser.open(_local_url(bind_host, bind_port))
        return

    restart_args = [
        sys.executable,
        "-m",
        "vagaxcore.cli",
        "serve",
        "--data-dir",
        str(resolved),
        "--host",
        bind_host,
        "--port",
        str(bind_port),
    ]
    recalculation = _Recalculation(resolved)
    if reload_watch:
        threading.Thread(
            target=_watch_for_changes,
            args=(recalculation, restart_args),
            daemon=True,
        ).start()
    else:
        restart_args.append("--no-reload")

    allow_lan_ips = bind_host in ("0.0.0.0", "::") or bool(scfg.get("allow_lan", False))  # noqa: S104
    app = create_app(
        resolved, auto_reload_templates=reload_watch, allow_lan_ips=allow_lan_ips, restart_args=restart_args,
        recalculation=recalculation,
    )
    if open_browser:
        threading.Thread(target=_open_browser_when_ready, args=(bind_host, bind_port), daemon=True).start()
    print(f"VagaXcore server -> http://{bind_host}:{bind_port}")
    remote = _serves_other_devices(bind_host, scfg)
    if remote:
        _announce_remote_access(resolved, bind_host, bind_port, scfg)
    _serve(app, bind_host, bind_port, remote=remote)


def _serves_other_devices(bind_host: str, scfg: dict[str, Any]) -> bool:
    """True when other devices can reach the server: a LAN bind, or a tunnel named in allowed_hosts."""
    loopback = bind_host in _LOOPBACK_HOSTS or bind_host.startswith("127.")
    return not loopback or bool(scfg.get("allow_lan")) or bool(scfg.get("allowed_hosts"))


def _announce_remote_access(data_dir: Path, host: str, port: int, scfg: dict[str, Any]) -> None:
    """Tell the person at the computer that other devices can connect, and with which link."""
    if not scfg.get("require_key_on_lan", True):
        print("[VagaXcore] Atenção: modo rede local sem chave. Qualquer aparelho nesta rede abre suas vagas e candidaturas.")
        return
    key_path = data_dir / ".access_key"
    try:
        key = key_path.read_text(encoding="utf-8").strip()
    except OSError:
        key = ""
    if not key:
        # The key stays on disk: it signs the access cookies and is never shown here.
        _new_access_key(key_path)
    if _container_gateway() and not _trusted_container_gateway():
        print("[VagaXcore] Rodando em container: todo acesso pede a chave, inclusive o deste computador.")
        print(f"[VagaXcore]   Abra http://<ENDEREÇO>:{port}/?k=<CHAVE>, com a chave que está em data/.access_key.")
        print("[VagaXcore]   Se a porta só abre neste computador (-p 127.0.0.1:...), inicie o container com")
        print("[VagaXcore]   VAGAXCORE_TRUST_CONTAINER_GATEWAY=1 para dispensar a chave.")
        return
    tunnel = [str(name) for name in scfg.get("allowed_hosts") or [] if str(name).strip()]
    if tunnel:
        link = f"https://{tunnel[0]}/parear"
    else:
        shown = "<IP-DESTE-COMPUTADOR>" if host in ("0.0.0.0", "::") else host  # noqa: S104
        link = f"http://{f'[{shown}]' if ':' in shown else shown}:{port}/parear"
    print("[VagaXcore] Outros aparelhos podem se conectar. Para liberar um aparelho:")
    print("[VagaXcore]   1. Neste computador, gere um código em Configurar > Sistema e coleta (vale 5 minutos, uso único).")
    print(f"[VagaXcore]   2. No aparelho, abra {link} e digite o código.")
    print("[VagaXcore] Sem navegador neste computador? `vxcore serve --new-key` mostra um link com a chave.")


def _serve(app: Flask, host: str, port: int, *, remote: bool) -> None:
    """Flask's own server is for development only, so other devices are served by Waitress."""
    if not remote:
        app.run(host=host, port=port, debug=False)
        return
    from waitress import serve

    # Enough threads for the page, the collection status polling and a few phones at once.
    serve(app, host=host, port=port, threads=16, ident="VagaXcore")
