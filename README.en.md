# VagaXcore

<div align="center">

<pre>
                                   ██╗     ██╗                                  
██╗   ██╗ █████╗  ██████╗  █████╗  ╚██╗   ██╔╝  ██████╗ ██████╗ ██████╗ ███████╗
██║   ██║██╔══██╗██╔════╝ ██╔══██╗  ╚██╗ ██╔╝  ██╔════╝██╔═══██╗██╔══██╗██╔════╝
██║   ██║███████║██║  ███╗███████║   ╚████╔╝   ██║     ██║   ██║██████╔╝█████╗  
╚██╗ ██╔╝██╔══██║██║   ██║██╔══██║   ██╔═██╗   ██║     ██║   ██║██╔══██╗██╔══╝  
 ╚████╔╝ ██║  ██║╚██████╔╝██║  ██║  ██╔╝  ██╗  ╚██████╗╚██████╔╝██║  ██║███████╗
  ╚═══╝  ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝ ██╔╝    ██╗  ╚═════╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝
                                   ╚═╝     ╚═╝                                  
                   Local-First · No Login · Open Source (MIT)
</pre>

</div>

**VagaXcore** (*Vaga Score* + *Vagas Core*): local-first job aggregator with transparent, evidence-based triage.

[![CI](https://github.com/Taresu/vagaxcore/actions/workflows/ci.yml/badge.svg)](https://github.com/Taresu/vagaxcore/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-teal.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB.svg)](https://www.python.org/downloads/)

[Leia em Português](README.md) · [MIT License](LICENSE) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

Searching for a job or internship already takes enough time, planning, effort, and energy. In the era of AI agents, that friction has escalated sharply: hiring pipelines rely on **ATS** (*Applicant Tracking System*) software and opaque screening criteria, while job boards are flooded with mass-generated applications.

**VagaXcore** exists to help you **separate signal from noise** without adding to the spam. It gathers public openings into a local interface (`http://127.0.0.1:7433`), runs a **transparent X-ray** of real requirements against your resume, surfaces work model and publication evidence, and keeps your applications organized **without uploading your data to third-party servers**, without mandatory logins, and without mass auto-apply bots.

<details>
<summary><strong>What is an ATS? Definition, verified research, and real-world platforms</strong></summary>

An **ATS** (*Applicant Tracking System*) is the software companies and recruiting agencies use to collect resumes, extract text, run knockout questions, filter profiles by keywords or criteria, and manage high-volume hiring pipelines. Not every ATS acts as an autonomous "rejection bot", yet rigid filters and opaque rankings routinely push qualified candidates out of human recruiters' view.

**What verifiable studies, audits, and meta-analyses show:**

- **Enterprise adoption ([Jobscan](https://www.jobscan.co/blog/fortune-500-use-applicant-tracking-systems/)):** roughly **97% to 99%** of Fortune 500 companies use an ATS (such as Workday, Oracle/Taleo, SAP SuccessFactors, iCIMS, and Greenhouse) to organize and search online applications.
- **Qualified talent screened out by rigid filters ([Harvard Business School & Accenture, 2021](https://www.hbs.edu/faculty/publications/60682), *Hidden Workers: Untapped Talent*):** **88% of employers** agree automated systems vet out qualified high-skills candidates, and **94%** agree on the same failure for middle-skills candidates, when resumes do not match exact job-description criteria.
- **Applicant reactions to algorithmic decisions ([Moritz et al., 2026](https://doi.org/10.1016/j.hrmr.2026.101135), *Human Resource Management Review*):** a meta-analysis of **30 studies** (**10,601 participants**, **591 effect sizes**) finds that algorithmic hiring lowers perceived procedural justice, trust, and employer attractiveness compared to human evaluation.
- **Bias in language-model resume screening ([Wilson & Caliskan, 2024](https://arxiv.org/abs/2407.20371), *AAAI/ACM AIES*):** across more than **3 million resume-to-job comparisons** with text embedding models, White-associated names were favored in **85.1%** of cases and female-associated names in **11.1%**, with pronounced intersectional disparities for Black males.
- **Opacity and governance ([Hunkenschroer & Luetge, 2022](https://doi.org/10.1007/s10551-022-05049-6), systematic review of 51 papers; [Raghavan et al., 2020](https://arxiv.org/abs/1906.09208), *ACM FAT\*/FAccT*):** academic reviews highlight the "black-box" opacity of commercial screening tools and emphasize human oversight and independent auditing.

**Platforms operating as ATS today:**
- **In Brazil:** [Gupy](https://www.gupy.io) (which absorbed Kenoby), [Sólides](https://solides.com.br/), and [Quickin](https://www.quickin.io/) (all collected via public endpoints by VagaXcore).
- **Global and remote tech hiring:** [Workday](https://www.workday.com), [Greenhouse](https://www.greenhouse.com), [Lever](https://www.lever.co), [Ashby](https://www.ashbyhq.com), [SmartRecruiters](https://www.smartrecruiters.com), [iCIMS](https://www.icims.com), [Oracle Recruiting](https://www.oracle.com/human-capital-management/recruiting/), and SAP SuccessFactors.

Read the full guide, research summary, and platform breakdown in [docs/ATS.en.md](docs/ATS.en.md).

</details>

### Overview of the 5 local screens

| Screen | What it provides |
| --- | --- |
| **Hoje** | Daily triage priorities, source health alerts, and direct manual search shortcuts. |
| **Vagas** | Full listing with filters for text, source, track, work model, Fit band, and internship status, **Prioridade de ação** sorting, and the **Raio-X do Fit** modal on each card. |
| **Candidaturas** | Local Kanban board (`Salvas`, `Prioridade`, `Candidatada`, `Entrevista`, `Proposta`, `Recusada`, `Arquivada`) with deadlines, notes, feedback, and funnel calibration. |
| **Mercado** | Aggregated skill gaps ("O que estudar"), track distribution, work-model breakdown, Fit bands, source coverage, and triage drop reasons. |
| **Configurar** | Browser-based first-run setup (auto-redirects when `data/config.yml` does not exist yet) and ongoing preference editing for resume upload (`.pdf`/`.txt`/`.md`), target seniority levels (internship, trainee, junior, mid, senior), work model (remote, hybrid, on-site, or any), contract type (internship, trainee, CLT, PJ, or any), tracks, cities, skills, and sources without manually editing YAML. |

## Screenshots

Local interface captured with **100% fictional demo data** (`Alex Silva`, illustrative companies and URLs) across light and dark themes.

![VagaXcore Hoje screen in light theme showing indicators, search shortcuts, and daily priorities](docs/screenshots/hoje.png)

<details>
<summary><strong>View more screens (Raio-X do Fit, Applications Kanban, Market, and Configurar)</strong></summary>

**Vagas with Raio-X do Fit modal (light theme):** transparent breakdown of the 4 Fit dimensions (Requirements /45, Area /20, Location /20, and Level /15).

![Fit diagnostic modal open on top of the Vagas listing](docs/screenshots/vagas-diagnostico.png)

**Candidaturas: local Kanban (dark theme):** track status, deadlines, notes, and feedback locally.

![Local Applications Kanban board in dark theme](docs/screenshots/candidaturas.png)

**Mercado e Lacunas (dark theme):** most requested missing skills, track distribution, work model, and Fit bands.

![Market and skill gaps dashboard in dark theme](docs/screenshots/mercado.png)

**Configurar (light theme):** browser-based first-run setup and ongoing editing of seniority levels, work model, contract type, tracks, skills, and sources.

![VagaXcore Configurar screen in light theme](docs/screenshots/configurar.png)

</details>

> [!NOTE]
> **Compatibility:** continuously tested in real-world use on **Linux Mint 22.3**, with no Docker required (optional Docker Compose support included below). **Ubuntu 24.04** and **Windows** are currently covered only by automated CI checks (not yet manually verified on a physical machine). Other Linux distributions (Debian, Fedora, Arch, Kali, and others) and macOS are expected to work as well; reports from other environments are welcome.

---

## Getting started

**Supported resumes:** PDF with extractable text, TXT, or Markdown. There is no built-in OCR: photos, PNG/JPG files, and scanned PDFs need local OCR and text review before import. Password-protected or corrupt PDFs are rejected. Import also stops when there is no text or no pack-recognized skill, preserving existing files. PDFs with columns, unusual fonts, or mixed page types can yield partial text; review imported skills in `data/candidate_profile.yml`.

You only need two tools on your machine to run VagaXcore:

- **[`git`](https://git-scm.com/doc):** version control tool used to clone the repository (alternatively, download the `.zip` archive from GitHub).
- **[`uv`](https://docs.astral.sh/uv/) (recommended):** Python package and environment manager maintained by Astral. It creates an isolated environment for this project and automatically downloads Python 3.12+ if it is not installed yet. See the [official `uv` installation docs](https://docs.astral.sh/uv/getting-started/installation/).
- **Alternative without `uv`:** **[Python 3.12+](https://www.python.org/downloads/)** with the built-in [`venv`](https://docs.python.org/3/library/venv.html) module and [`pip`](https://pip.pypa.io/en/stable/).

<details>
<summary><strong>Linux or macOS (Bash/Zsh): complete guide</strong></summary>

*(Continuously tested in real-world use on Linux Mint 22.3; Ubuntu 24.04 covered only in automated CI, and other Linux distributions/macOS not yet tested.)*

#### 1. Install `uv` (if not already installed)

See all official methods in the [`uv` installation documentation](https://docs.astral.sh/uv/getting-started/installation/).

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
# Package-manager alternatives:
# brew install uv   (macOS or Linuxbrew)
# pacman -S uv      (Arch Linux)
# pipx install uv   (if you already use pipx)
```

Then open a new terminal or run `source ~/.local/bin/env` so `uv` is available on your `PATH`.

#### 2. Clone, configure, and run

```bash
git clone https://github.com/Taresu/vagaxcore.git
cd vagaxcore
uv sync

# Initial test with the bundled fictional CV (or pass your own .pdf, .txt, or .md resume):
uv run vcore init --pack tech-br --cv examples/tech-junior/sample_cv.md
uv run vcore doctor
uv run vcore run
uv run vcore serve
```

Then open **`http://127.0.0.1:7433`** in your browser.

During interactive setup (`vcore init`), press **Enter** to accept `[bracketed]` defaults or skip prompts labeled `[Enter para pular]`.

#### Alternative without `uv` (`venv` and `pip`)

If you prefer standard Python 3.12+ tooling ([`venv`](https://docs.python.org/3/library/venv.html) and [`pip`](https://pip.pypa.io/en/stable/)):

```bash
git clone https://github.com/Taresu/vagaxcore.git
cd vagaxcore
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
vcore init --pack tech-br --cv examples/tech-junior/sample_cv.md
vcore doctor && vcore run && vcore serve
```

#### Daily scheduling on Linux (`systemd --user`)

Via [systemd timers](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html):

```bash
uv run vcore schedule install --time 08:30
uv run vcore schedule status
```

</details>

<details>
<summary><strong>Windows 11 (PowerShell): complete guide</strong></summary>

*(Covered by automated CI checks on Windows; not yet manually verified on a physical machine.)*

#### 1. Install `uv` (if not already installed)

See all official methods in the [`uv` installation documentation](https://docs.astral.sh/uv/getting-started/installation/).

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
# Alternative via winget:
# winget install --id=astral-sh.uv -e
```

Reopen PowerShell after installing so your `PATH` refreshes.

#### 2. Clone, configure, and run

```powershell
git clone https://github.com/Taresu/vagaxcore.git
cd vagaxcore
uv sync

# Initial test with the bundled fictional CV (or pass your own .pdf, .txt, or .md resume):
uv run vcore init --pack tech-br --cv examples\tech-junior\sample_cv.md
uv run vcore doctor
uv run vcore run
uv run vcore serve
```

Then open **`http://127.0.0.1:7433`** in your browser.

During interactive setup (`vcore init`), press **Enter** to accept `[bracketed]` defaults or skip prompts labeled `[Enter para pular]`.

#### Alternative without `uv` (`venv` and `pip`)

If you prefer standard Python 3.12+ tooling ([`venv`](https://docs.python.org/3/library/venv.html) and [`pip`](https://pip.pypa.io/en/stable/)):

```powershell
git clone https://github.com/Taresu/vagaxcore.git
cd vagaxcore
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
vcore init --pack tech-br --cv examples\tech-junior\sample_cv.md
vcore doctor
vcore run
vcore serve
```

#### Daily scheduling on Windows (Task Scheduler)

Via [Windows Task Scheduler](https://learn.microsoft.com/en-us/windows/win32/taskschd/task-scheduler-start-page):

```powershell
uv run vcore schedule install --time 08:30
uv run vcore schedule status
```

</details>

<details>
<summary><strong>Docker (optional, isolated, no local Python/uv needed)</strong></summary>

If you already use Docker, you can run VagaXcore isolated (non-root user, `read_only` filesystem, `cap_drop: ALL`, `no-new-privileges`, and host binding restricted to `127.0.0.1:7433`).

On Linux, first run `export VAGAXCORE_UID=$(id -u) VAGAXCORE_GID=$(id -g)` in the same terminal so files in `data/` belong to your user. On Windows with Docker Desktop and Linux containers, the defaults are sufficient; use `New-Item -ItemType Directory -Force data` in PowerShell instead of `mkdir -p data`.

```bash
mkdir -p data
docker compose build

# Initial setup with the bundled fictional CV
# (to use your own resume, copy it to data/my_cv.pdf and pass --cv /app/data/my_cv.pdf):
docker compose run --rm vagaxcore init --pack tech-br --cv examples/tech-junior/sample_cv.md
docker compose run --rm vagaxcore doctor
docker compose run --rm vagaxcore run --no-open

# Start the local web UI in the background:
docker compose up -d
```

Then open **`http://127.0.0.1:7433`** in your browser. Your local data stays strictly inside `./data`.

Edit configuration files directly in `./data`: opening the host computer's editor from the UI is unavailable inside the container. To schedule collections, configure the host system scheduler to run `docker compose run --rm vagaxcore run --no-open` from the project directory. The base image excludes the optional `boards`/`playwright` extras; sources that need them require a customized image.

To stop or rebuild the container:

```bash
docker compose down
docker compose build --no-cache && docker compose up -d
```

</details>

<details>
<summary><strong>Next steps (Linux and Windows): internship mode, quick run, extras, and development</strong></summary>

- **Test internship mode** with the bundled fictional CV:
  ```bash
  uv run vcore init --pack tech-br --cv examples/tech-estagio/sample_cv.md
  ```
- **Test the Information Security / Cybersecurity focus** (bundled fictional persona `examples/tech-seguranca/`):
  ```bash
  uv run vcore init --pack tech-br --cv examples/tech-seguranca/sample_cv.md
  ```
- **Run a quick test collection** (no optional extras required):
  ```bash
  uv run vcore run --sources gupy,solides,programathor,meuhome --no-open
  ```
- **Install optional extras** ([`python-jobspy`](https://github.com/speedyapply/JobSpy) for Indeed/Glassdoor and [Playwright](https://playwright.dev/python/docs/intro) for JS-rendered pages):
  ```bash
  uv sync --extra all
  uv run playwright install chromium
  ```
- **Contributor environment** (to run `ruff` and `pytest`):
  ```bash
  uv sync --extra dev
  uv run ruff check src tests && uv run pytest -v
  ```
- **CLI aliases:** both `vagaxcore` and `vcore` invoke the same CLI (`init`, `doctor`, `run`, `serve`, `schedule`).

</details>

<details>
<summary><strong>Access from your phone (local Wi-Fi or Tailscale)</strong></summary>

By default, VagaXcore binds strictly to `127.0.0.1:7433` (your computer only). When you want to review openings, update your Kanban board, or adjust preferences from your phone, use one of two safe options:

#### Option 1: Same Wi-Fi (local network)

1. Find your computer's local IP address:
   - **Linux / macOS:** `hostname -I` (use your LAN address, e.g. `192.168.x.x`)
   - **Windows (PowerShell):** `ipconfig` (`IPv4 Address` of your Wi-Fi/Ethernet adapter)
2. Start the server listening on the local network (without changing `data/config.yml` permanently):
   ```bash
   uv run vcore serve --host 0.0.0.0 --port 7433
   ```
3. On your phone's browser (connected to the same Wi-Fi), open `http://<COMPUTER-IP>:7433`.
4. **If your phone cannot connect:** check whether your OS firewall (`ufw` on Linux or Windows Firewall) is blocking port `7433` on the local network. Stop the server with `Ctrl+C` when finished.

> **Shared Wi-Fi:** to require an access key even on the local network, generate one with `uv run vcore serve --new-key`, set `require_key_on_lan: true` under `server:` in `data/config.yml`, and open `http://<IP>:7433/?k=<KEY>` once on your phone (the server sets an HMAC-signed `HttpOnly` cookie valid for 90 days). Desktop-only routes (such as opening the local editor) remain blocked outside your computer.

#### Option 2: Tailscale Serve (recommended for ongoing use and away from home, with HTTPS)

1. Keep VagaXcore bound strictly to `127.0.0.1:7433` (no LAN exposure):
   ```bash
   uv run vcore serve
   ```
2. In another terminal, publish privately only to your own authenticated devices via [Tailscale Serve](https://tailscale.com/kb/1312/serve):
   ```bash
   tailscale serve --bg 7433
   ```
3. Open the private HTTPS URL printed by Tailscale (`https://<your-machine>.<your-tailnet>.ts.net`) on your phone with the Tailscale app active.
4. To disable access later:
   ```bash
   tailscale serve reset
   ```

</details>

---

## How it works

<details>
<summary><strong>Why VagaXcore exists (ATS, ethical applications, and Fit breakdown)</strong></summary>

Large-scale hiring relies on **ATS** (*Applicant Tracking Systems*) such as Gupy, Sólides, Quickin, Workday, and Greenhouse (see definition, verified studies, and statistics in [docs/ATS.en.md](docs/ATS.en.md)).

Recruiters, hiring platforms, and candidates already use automation and AI at scale. Answering a saturated market with more mass auto-apply bots or dishonest keyword stuffing degrades the signal for everyone and puts candidate accounts at risk. **VagaXcore** takes the opposite stance: use automation **for clarity, not spam**, focusing your human energy strictly on roles with genuine fit:

- **Human decisions only:** no auto-apply and no spam. You choose every single job you apply to.
- **No mandatory logins:** logged-in LinkedIn cookie scraping (`li_at`) is intentionally excluded to protect your account.
- **Transparent, evidence-based triage:** the **Fit score (0 to 100)** evaluates the **job for the candidate**. It is **not** a simulator of proprietary ATS algorithms and **not** a punitive candidate score.

| Dimension | Weight | What it evaluates |
| --- | --- | --- |
| **Requirements** | 0 to 45 | Share of recognized technical terms in the posting backed by evidence in your local profile (smoothed for short postings). |
| **Area / Track** | 0 to 20 | Match between the posting title or scope and your target roles (normalizing Portuguese gender inflections). |
| **Location** | 0 to 20 | Geographic priority parameterized by city/metro area, state, remote work, or out-of-region roles. |
| **Level / Seniority** | 0 to 15 | Alignment with your selected mode (`internship`, `junior/trainee`, or `mid`), applying caps when a role falls outside your target level. |

</details>

<details>
<summary><strong>Sources, seniority modes, and Tech BR pack</strong></summary>

- **Public no-login sources:** Gupy portal API, [Sólides official public candidate MCP](https://solides.com.br/lp/mcp-solides-vagas/), Quickin (incremental sitemap and JSON-LD), LinkedIn public guest search, Catho, Indeed BR and Glassdoor (via optional [`python-jobspy`](https://github.com/speedyapply/JobSpy)), ProgramaThor, Trampos.co, and MeuHome. Technical notes and verified pitfalls are documented in [docs/SOURCES_NOTES.md](docs/SOURCES_NOTES.md).
- **Optional BYOK discovery (`.env`):** public LinkedIn hiring posts (`linkedin_posts`) using your own Tavily, Serper, or Brave API key.
- **Ready-to-use seniority modes:**
  - **Graduated / Junior** (`examples/tech-junior/`): junior/trainee = 15/15, mid = 10/15, senior/specialist capped at 60, internships excluded.
  - **Internship** (`examples/tech-estagio/`): `only_internships: true`, inverted curve (internship = 15/15, mid/senior capped), and Gupy `vacancy_type_internship` sweep.
- **Tech BR pack (`packs/tech-br.yml`):** PT/EN synonyms and dedicated query tiers across Backend, Frontend, Fullstack, Mobile, Cloud/DevOps, Data/AI, QA, and Information Security / Cybersecurity (SOC/Blue Team, CSIRT/Incident Response, AppSec, DevSecOps, Pentest/Red Team, Cloud Security, Vulnerability Management, IAM, GRC/ISO 27001/LGPD, Network Security, and AI Security), non-tech noise exclusions (including workplace safety, physical/private security, loss prevention, and access-control guards), and quick search shortcuts.

</details>

<details>
<summary><strong>Customize or fork it for your career field</strong></summary>

Every job search has its own nuances. VagaXcore is released under the **MIT** license so you can adapt it freely:

- **Quick local adjustments:** edit `data/config.yml` (target roles, cities, enabled sources, and exclusions) and `data/candidate_profile.yml` (your real skills and evidence).
- **Want to change the search rules, filters, or scoring criteria (or adapt it to another profession beyond Tech)?** Click **Fork** on GitHub to maintain your own tailored version, or publish a separate plugin/pack using the official extension points (`entry_points` and hooks documented in [docs/SCHEMAS.md](docs/SCHEMAS.md)).
- If an improvement could help other job seekers too, Pull Requests are always welcome (see [CONTRIBUTING.md](CONTRIBUTING.md)).

</details>

<details>
<summary><strong>Optional AI-agent workflow</strong></summary>

VagaXcore runs completely standalone from the terminal and browser. If you choose to open your local clone with coding agents such as Claude Code, Codex, or Antigravity, [AGENTS.md](AGENTS.md) and [CLAUDE.md](CLAUDE.md) instruct the agent to refine truthful evidence inside `data/candidate_profile.yml` without fabricating skills and without exposing `data/` or `.env`.

</details>

<details>
<summary><strong>Security & privacy</strong></summary>

- **Local-only by default:** binds strictly to `127.0.0.1:7433` (zero network exposure).
- **Hardened headers:** `X-Robots-Tag: noindex`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `CSP: frame-ancestors 'self'`, and `Cache-Control: no-store` on `/api/` routes.
- **XSS protection on external links:** job URLs are validated to allow only `http://` and `https://` (`safe_http_url`), blocking schemes like `javascript:` and `data:`. Posting descriptions are HTML-escaped before highlighting terms.
- **SSRF protection:** optional employer-page lookups (`--resolve-employer`) block `localhost`, `.local`, `.internal`, loopback, and private, link-local, or reserved IP ranges.
- **Optional private remote access:** when exposing strictly to your own devices via [Tailscale Serve](https://tailscale.com/kb/1312/serve) (`100.64.0.0/10`), the server provides HMAC-signed cookies (`vcore serve --new-key`), rate limiting, and CSRF origin checks (`Origin` / `Sec-Fetch-Site`).
- **Reliable persistence:** atomic UTF-8 writes with short Windows retry and cross-platform locking via [`filelock`](https://py-filelock.readthedocs.io/en/latest/).

</details>

---

## Reference documentation & credits

- [docs/ATS.en.md](docs/ATS.en.md): what an ATS is, verified studies, meta-analyses, statistics, and real-world platforms.
- [CHANGELOG.md](CHANGELOG.md): release history and public roadmap (SemVer).
- [docs/DESIGN.md](docs/DESIGN.md): conceptual identity, brand mark, color system, and visual guidelines.
- [docs/SCHEMAS.md](docs/SCHEMAS.md): versioned schemas (`config.yml`, `jobs.json`), plugins (`entry_points`), and extension hooks.
- [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md): direct dependencies, official APIs/MCPs, and conceptual inspirations.
- [docs/SOURCES_NOTES.md](docs/SOURCES_NOTES.md): sanitized technical notes on sources, APIs, and verified limitations.
- [AGENTS.md](AGENTS.md): engineering guide for contributors and local agents.
- License: [MIT](LICENSE).
