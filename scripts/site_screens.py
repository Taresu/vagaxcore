"""Take the screenshots the website and the READMEs show (site/telas/ and site/hoje.png).

Runs the app on fictional jobs in a temporary folder, so nobody's data/ takes part. Needs ImageMagick:

    uv sync --extra dev --extra playwright
    uv run playwright install chromium
    uv run python scripts/site_screens.py
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from vagaxcore import __version__

REPO_ROOT = Path(__file__).resolve().parents[1]
SITE = REPO_ROOT / "site"
COMPUTER = {"viewport": {"width": 1280, "height": 820}}
PHONE = {"viewport": {"width": 390, "height": 640}, "device_scale_factor": 2, "is_mobile": True, "has_touch": True}

# Source, title, company, place, work model, days since posted, days to the deadline, text.
JOBS: list[tuple[str, str, str, str, str, int, int | None, str]] = [
    ("Gupy", "Desenvolvedor Backend Python Júnior", "NuvemSul Tecnologia", "São Paulo, SP", "hibrido", 1, 12,
     "Requisitos: Python, FastAPI, PostgreSQL, Git, Docker e testes com Pytest. Diferencial: Kafka e AWS."),
    ("Sólides", "Pessoa Desenvolvedora Fullstack Júnior", "InovaWeb Sistemas", "São Paulo, SP", "hibrido", 2, 9,
     "Requisitos: Django, React, TypeScript, PostgreSQL, Git e Docker. Diferencial: CI/CD."),
    ("Quickin", "Desenvolvedor Python Trainee", "Lume Sistemas", "Remoto, Brasil", "remoto", 1, 10,
     "Requisitos: Python, SQL, PostgreSQL, Git, Linux e Flask. Mentoria técnica e projetos reais."),
    ("LinkedIn", "Backend Developer Júnior", "VeloPay Tech", "Remoto, Brasil", "remoto", 3, 14,
     "Requisitos: FastAPI, PostgreSQL, Docker, Git, Python e Redis. Diferencial: Kafka e AWS."),
    ("Catho", "Desenvolvedor Python Júnior", "Grupo Vértice Fictício", "São Paulo, SP", "presencial", 3, 7,
     "Requisitos: Python, Django, SQL, PostgreSQL, Linux e Git. "
     "Também fará service desk, manutenção de impressoras e suporte técnico presencial."),
    ("Gupy", "Engenheiro de Software Júnior", "ObservaCloud", "Remoto, Brasil", "remoto", 2, 15,
     "Requisitos: Docker, Linux, Git, Python, Kubernetes e Terraform. Diferencial: AWS."),
    ("Trampos.co", "Desenvolvedor Frontend Júnior", "CodeBase Studio", "São Paulo, SP", "hibrido", 5, None,
     "Requisitos: React, TypeScript, JavaScript, HTML, CSS e Git. Diferencial: Next.js e Cypress."),
    ("ProgramaThor", "Desenvolvedor Fullstack Júnior", "FinTrack Digital", "Remoto, Brasil", "remoto", 3, None,
     "Requisitos: Python, Django, React, PostgreSQL, Docker e AWS. Processo com teste técnico."),
    ("Sólides", "Analista de Dados Júnior", "DataPonte Exemplo", "São Paulo, SP", "hibrido", 6, 8,
     "Requisitos: SQL, Python, Pandas, Power BI, Git e ETL. Criação de painéis."),
    ("LinkedIn", "Analista de QA Júnior", "TestaBem Softwares", "Remoto, Brasil", "remoto", 2, 11,
     "Requisitos: Pytest, Playwright, Git, SQL, Python e CI/CD."),
    ("Quickin", "Desenvolvedor de Integrações Júnior", "Rota Norte Exemplo", "Campinas, SP", "presencial", 7, None,
     "Requisitos: API REST, Python, SQL, Git, RabbitMQ e Docker. Diferencial: Kafka."),
    ("Gupy", "Desenvolvedor Backend Pleno", "Horizonte Digital Fictício", "Belo Horizonte, MG", "presencial", 4, 13,
     "Requisitos: Java, Spring Boot, Kafka, AWS, Kubernetes e PostgreSQL."),
]
ABOUT = (
    "Empresa fictícia de tecnologia busca pessoa para o time de produto. Você vai trabalhar com quem já está no "
    "projeto, participar das reuniões da semana e receber acompanhamento. Oferecemos horário flexível, vale-refeição, "
    "plano de saúde e apoio para estudar. O processo tem uma conversa com o time e uma entrevista com a liderança."
)
# The other results of the same search, so the screens show about as many jobs as a real one: hundreds, few with a
# high Fit. Title, requirements.
OTHER_ROLES = [
    ("Analista de Suporte", "Requisitos: Windows, redes, ITIL e atendimento a usuários."),
    ("Desenvolvedor Java", "Requisitos: Java, Spring Boot, Kafka, Oracle e JUnit."),
    ("Desenvolvedor .NET", "Requisitos: C#, .NET, SQL Server, Azure e Angular."),
    ("Desenvolvedor PHP", "Requisitos: PHP, Laravel, MySQL, Vue e Linux."),
    ("Desenvolvedor Mobile", "Requisitos: Kotlin, Android, Swift, Firebase e Git."),
    ("Engenheiro de Dados", "Requisitos: Spark, Airflow, Databricks, SQL e AWS."),
    ("Analista de Dados", "Requisitos: SQL, Power BI, Excel e modelagem de dados."),
    ("Analista de Segurança da Informação", "Requisitos: SIEM, EDR, ISO 27001 e resposta a incidentes."),
    ("Engenheiro DevOps", "Requisitos: Kubernetes, Terraform, AWS, Ansible e Prometheus."),
    ("Analista de QA", "Requisitos: Selenium, Cypress, Postman e testes de regressão."),
    ("Desenvolvedor Frontend", "Requisitos: Angular, TypeScript, Sass e testes com Jest."),
    ("Desenvolvedor Python", "Requisitos: Python, Django, AWS, Kafka, Kubernetes e Terraform."),
    ("Desenvolvedor Backend", "Requisitos: Go, gRPC, Kafka, MongoDB e Kubernetes."),
]
OTHER_LEVELS = ["Júnior", "Pleno", "Sênior", "Pleno", "Júnior", "", "Sênior"]
OTHER_PLACES = [
    ("Rio de Janeiro, RJ", "presencial"), ("Remoto, Brasil", "remoto"), ("Curitiba, PR", "hibrido"),
    ("Recife, PE", "presencial"), ("São Paulo, SP", "hibrido"), ("Porto Alegre, RS", "presencial"),
    ("Belo Horizonte, MG", "hibrido"), ("Florianópolis, SC", "presencial"), ("Campinas, SP", "presencial"),
    ("Salvador, BA", "presencial"), ("Fortaleza, CE", "hibrido"),
]
OTHER_COMPANIES = ["Aurora", "Horizonte", "Pampa", "Litoral", "Cerrado", "Serra", "Ipê", "Mangue", "Planalto", "Farol"]
OTHER_KINDS = ["Sistemas", "Digital", "Tecnologia", "Serviços", "Dados", "Soluções", "Software"]
OTHER_SOURCES = ["Gupy", "LinkedIn", "Catho", "Gupy", "Sólides", "ProgramaThor", "LinkedIn", "Quickin", "Trampos.co"]
OTHER_TOTAL = 249  # About 240 are kept: the average of the 30 area and specialty pairs on Dec 30, 2026.


def _pick(items: list[Any], step: int) -> Any:
    return items[step % len(items)]


def _other_jobs() -> list[tuple[str, str, str, str, str, int, int | None, str]]:
    jobs = []
    for n in range(OTHER_TOTAL):
        role, text = _pick(OTHER_ROLES, n)
        place, model = _pick(OTHER_PLACES, n // 3)
        company = f"{_pick(OTHER_COMPANIES, n // 7)} {_pick(OTHER_KINDS, n)} Fictícia {n + 1}"
        title = f"{role} {_pick(OTHER_LEVELS, n // 2)}".strip()
        jobs.append((_pick(OTHER_SOURCES, n), title, company, place, model, 1 + n % 28, None, text))
    return jobs


# Job, stage, days to the deadline, note.
APPLICATIONS: list[tuple[int, str, int | None, str]] = [
    (8, "saved", 8, "Revisar exemplos de SQL e ETL."),
    (5, "saved", 15, "Estudar Terraform antes de enviar."),
    (1, "shortlisted", 9, "Destacar o projeto com Django."),
    (0, "applied", None, "Enviei com o link do repositório."),
    (3, "interview", 3, "Conversa técnica na quinta, às 14h."),
]


def _write_demo(folder: Path) -> None:
    today = date.today()

    def day(offset: int) -> str:
        return (today + timedelta(offset)).isoformat()

    for name in ("config.yml", "candidate_profile.yml"):
        shutil.copyfile(REPO_ROOT / "examples" / "tech-junior" / name, folder / name)
    jobs: list[dict[str, Any]] = []
    for index, (source, title, company, place, model, age, deadline, text) in enumerate([*JOBS, *_other_jobs()]):
        url = f"https://example.com/vaga/{index}"
        posted = day(-age)
        job = {
            "id": f"demo_{index}", "source": source, "title": title, "company": company, "location": place,
            "modality": model, "description": f"{ABOUT} {text}", "url": url, "apply_url": url, "posted_at": posted,
            "publication_evidence": {
                "value": posted, "basis": "first_publication", "confidence": "high", "source": source, "url": url,
            },
        }
        if deadline is not None:
            job["deadline"] = day(deadline)
        jobs.append(job)
    (folder / "output").mkdir()
    (folder / "output" / "raw_jobs.json").write_text(json.dumps(jobs, ensure_ascii=False), encoding="utf-8")
    now = f"{today.isoformat()}T10:00:00-03:00"
    applications = {}
    for index, status, deadline, note in APPLICATIONS:
        job = jobs[index]
        applications[job["id"]] = {
            "job_id": job["id"], "status": status, "title": job["title"], "company": job["company"],
            "url": job["url"], "note": note, "history": [{"status": status, "at": now}], "updated_at": now,
            **({"deadline": day(deadline)} if deadline is not None else {}),
        }
    (folder / "applications.json").write_text(json.dumps(applications, ensure_ascii=False), encoding="utf-8")


def _take(url: str, shots: Path) -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=os.environ.get("VAGAXCORE_CHROMIUM") or None,
            env={**os.environ, "LANG": "pt_BR.UTF-8", "LANGUAGE": "pt_BR"},  # Time fields follow the system language.
        )
        for theme, dark in (("light", ""), ("dark", "-escuro")):
            for device, phone in ((COMPUTER, ""), (PHONE, "-celular")):
                context = browser.new_context(**device, locale="pt-BR", color_scheme=theme)
                context.add_init_script(f"localStorage.setItem('vagaxcore-theme', '{theme}')")
                context.add_init_script("localStorage.setItem('vagaxcore_area_notice_kept', '1')")
                page = context.new_page()
                for name, path in (
                    ("hoje", "/"), ("raio-x", "/vagas"), ("candidaturas", "/candidaturas"), ("mercado", "/mercado"),
                    ("configurar", "/configurar"), ("aparencia", "/configurar#sistema"),
                ):
                    page.goto("about:blank")
                    page.goto(url + path, wait_until="load")
                    if name == "raio-x":
                        card = page.locator(".job-item", has_text="Grupo Vértice")
                        card.get_by_role("button", name="Nota detalhada").click()
                        page.locator("#fit-dialog").evaluate("(dialog) => dialog.scrollTo(0, 0)")
                    elif name == "candidaturas":
                        page.locator(".kanban-card").first.wait_for()
                    elif name == "aparencia":
                        page.get_by_role("tab", name="Sistema e coleta").click()
                    page.wait_for_timeout(400)
                    page.screenshot(path=shots / f"{name}{phone}{dark}.png")
                context.close()
        browser.close()


def stamp_page() -> None:
    """Change the address of the screens with their content, so browsers drop the copies they saved."""
    screens = sorted((SITE / "telas").glob("*.webp"))
    digest = hashlib.sha256(b"".join(path.read_bytes() for path in screens)).hexdigest()[:10]
    page = SITE / "index.html"
    text = page.read_text(encoding="utf-8")
    text = re.sub(r"(\./telas/[a-z-]+\.webp)(?:\?v=\w+)?", rf"\1?v={digest}", text)
    text = re.sub(r'( id="telas")(?: data-app-version="[^"]*")?', rf'\1 data-app-version="{__version__}"', text, count=1)
    page.write_text(text, encoding="utf-8", newline="\n")


def main() -> int:
    convert = shutil.which("magick") or shutil.which("convert")
    if not convert:
        print("Install ImageMagick first.", file=sys.stderr)
        return 1
    with tempfile.TemporaryDirectory() as temporary:
        data, shots = Path(temporary, "data"), Path(temporary, "shots")
        data.mkdir()
        shots.mkdir()
        _write_demo(data)
        env = {**os.environ, "VAGAXCORE_NO_BROWSER": "1", "VAGAXCORE_NO_UPDATE_CHECK": "1"}
        cli = [sys.executable, "-m", "vagaxcore.cli"]
        subprocess.run([*cli, "run", "--rerender", "--no-open", "--data-dir", str(data)], check=True, env=env)  # noqa: S603
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        url = f"http://127.0.0.1:{port}"
        server = subprocess.Popen(  # noqa: S603
            [*cli, "serve", "--no-reload", "--port", str(port), "--data-dir", str(data)], env=env,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        try:
            for _ in range(100):
                try:
                    urllib.request.urlopen(f"{url}/health", timeout=1).close()  # noqa: S310
                    break
                except (urllib.error.URLError, OSError):
                    time.sleep(0.2)
            _take(url, shots)
        finally:
            server.terminate()
            server.wait(timeout=15)
        # Sharp YUV keeps colored text readable.
        options = ["-quality", "88", "-define", "webp:method=6", "-define", "webp:use-sharp-yuv=true"]

        def to_webp(shot: Path) -> None:
            target = SITE / "telas" / f"{shot.stem}.webp"
            subprocess.run([convert, str(shot), *options, str(target)], check=True)  # noqa: S603

        with ThreadPoolExecutor(4) as pool:
            list(pool.map(to_webp, shots.glob("*.png")))
        # Link previews do not read WebP everywhere, so the home page shares a PNG.
        subprocess.run([convert, str(shots / "hoje.png"), "-strip", str(SITE / "hoje.png")], check=True)  # noqa: S603
    stamp_page()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
