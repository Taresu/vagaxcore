<div align="center">

<img src="src/vagaxcore/web/static/favicon.svg" width="88" height="88" alt="VagaXcore logo">

# VagaXcore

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

**VagaXcore** (*Vaga Score* + *Vagas Core*) is a free, **open-source, local-first job aggregator** for Brazil. It gathers postings from several job boards, shows how well each one matches your resume, and tracks your applications on a **Kanban** board. Everything runs on your computer, with no mandatory login and no automatic applications.

<div align="center">

[![CI](https://github.com/Taresu/vagaxcore/actions/workflows/ci.yml/badge.svg)](https://github.com/Taresu/vagaxcore/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/Taresu/vagaxcore?color=0f766e&label=Release)](https://github.com/Taresu/vagaxcore/releases/latest) [![License: MIT](https://img.shields.io/badge/License-MIT-teal.svg)](LICENSE) [![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB.svg)](https://www.python.org/downloads/)

### [Download and install](https://vagaxcore.thales-salata.dev/)

Available for Windows, macOS, and Linux (page in Portuguese)

---

[Overview](#overview) · [Install](#getting-started) · [Why use it](#why-use-vagaxcore) · [How it works](#how-it-works) · [Security](#security-and-privacy) · [FAQ](#frequently-asked-questions-faq)

[Leia em português](README.md)

</div>

```mermaid
%%{init: {"theme": "base", "themeVariables": {"git0": "#334155", "gitBranchLabel0": "#ffffff", "cScale1": "#1d64a8", "cScaleLabel1": "#ffffff", "cScaleInv1": "#1d64a8", "cScale2": "#b45309", "cScaleLabel2": "#ffffff", "cScaleInv2": "#b45309", "cScale3": "#7c4a9e", "cScaleLabel3": "#ffffff", "cScaleInv3": "#7c4a9e", "cScale4": "#0f766e", "cScaleLabel4": "#ffffff", "cScaleInv4": "#0f766e"}}}%%
mindmap
  root((VagaXcore))
    Collects
      Gupy, Sólides and Quickin
      Public LinkedIn and Catho
      Indeed and other sources
    Evaluates
      Removes hidden text
      Merges repeated postings
      Explained Fit from 0 to 100
    Organizes
      Hoje and Vagas
      Applications Kanban
      Market gaps
    Protects
      Data stays on your computer
      No mandatory login
      You decide where to apply
```

## Overview

Searching for a job or internship already demands enough time, planning, and energy. In the era of AI agents, that friction escalated sharply: employers filter high volumes through **ATS** software, while job boards fill up with mass-generated automated applications.

**VagaXcore** helps you **separate signal from noise** without adding to the spam: it gathers public listings from **Gupy, Sólides, Quickin, LinkedIn public guest search, Catho, Indeed, Glassdoor, ProgramaThor, Trampos.co, and MeuHome**, removes text hidden in postings, compares the requirements with your resume, and keeps your applications organized.

![VagaXcore Hoje screen: local-first job aggregator with Fit scores (0 to 100), filters, Gupy and LinkedIn shortcuts, and daily priorities](docs/screenshots/hoje.png)

### The 5 local screens

| Screen | What it provides |
| --- | --- |
| <img src="docs/icons/hoje.svg" width="16" height="16" alt="" align="absmiddle"> **Hoje** | Daily triage priorities, source health alerts, and direct manual search shortcuts. |
| <img src="docs/icons/vagas.svg" width="16" height="16" alt="" align="absmiddle"> **Vagas** | Full listing with filters for text, source, track, work model, Fit band, and internship status, `+N cidade(s)` multi-city grouping badges, **Prioridade de ação** sorting, and the **Raio-X do Fit** modal. The **+ Analisar vaga avulsa** button evaluates a posting you got by message or referral. |
| <img src="docs/icons/candidaturas.svg" width="16" height="16" alt="" align="absmiddle"> **Candidaturas** | Local Kanban board (`Salvas`, `Prioridade`, `Candidatada`, `Entrevista`, `Proposta`, `Recusada`, `Arquivada`) with deadlines, notes, feedback, and funnel calibration. |
| <img src="docs/icons/mercado.svg" width="16" height="16" alt="" align="absmiddle"> **Mercado** | Aggregated skill gaps ("O que estudar"), track distribution, work-model breakdown, Fit bands, source coverage, and triage drop reasons. |
| <img src="docs/icons/configurar.svg" width="16" height="16" alt="" align="absmiddle"> **Configurar** | Browser-based first-run setup (auto-redirects when `data/config.yml` is absent) and ongoing editing of resume upload (`.pdf`/`.docx`/`.txt`/`.md`), seniority levels (internship, trainee, junior, mid, senior), work model (remote, hybrid, on-site, or any), contract type (internship, trainee, CLT, PJ, or any), tracks, cities, and sources. |

<details>
<summary><strong>View more screens (Raio-X do Fit, Applications Kanban, Market, and Configurar)</strong></summary>

**Vagas with Raio-X do Fit modal (light theme):** transparent breakdown of the 4 Fit dimensions (Requirements /45, Area /20, Location /20, and Level /15).

![VagaXcore Raio-X do Fit modal open over the jobs list showing requirements, area, location, and level scores](docs/screenshots/vagas-diagnostico.png)

**Candidaturas: local Kanban (dark theme):** track status, deadlines, notes, and feedback locally.

![VagaXcore local applications Kanban board in dark theme](docs/screenshots/candidaturas.png)

**Mercado e Lacunas (dark theme):** most requested missing skills, track distribution, work model, and Fit bands.

![VagaXcore Market and skill gaps dashboard in dark theme with track and work model charts](docs/screenshots/mercado.png)

**Configurar (light theme):** browser-based first-run setup and ongoing editing of seniority levels, work model, contract type, tracks, skills, and sources.

![VagaXcore Configurar screen in light theme with resume upload and preference controls](docs/screenshots/configurar.png)

</details>

> **Screenshot data:** every screenshot uses 100% fictional demo data (`Alex Silva`, illustrative companies and URLs).
>
> **Compatibility:** continuously tested in real-world use on **Linux Mint 22.3** (with or without Docker). On **Ubuntu 24.04**, **Windows**, and **macOS**, the test suite, installation, and updates run in CI (not yet manually verified on a physical machine). Other Linux distributions are expected to work as well.

---

## Getting started

This is the fastest way. Prefer Git, Docker, or the terminal? See [More options](#more-options). The interface is in Portuguese.

1. **Download** [**vagaxcore.zip**](https://github.com/Taresu/vagaxcore/releases/latest/download/vagaxcore.zip).
2. **Extract** it somewhere permanent, such as your home folder. Your data lives in that folder.
3. **Open** the launcher for your system, inside the `vagaxcore` folder:
   - **Windows:** double-click `iniciar-windows.bat`
   - **macOS:** double-click `iniciar-mac.command`
   - **Linux:** run `./iniciar-mac-linux.sh` in a terminal
4. **Set it up** on the page that opens in your browser: choose your field, upload your resume, and click **Salvar preferências** (save).
5. Click **Buscar vagas agora** (find jobs now). Done!

The first time, step 3 takes a few minutes because it downloads what is missing. Keep the window open while you use it. On other days, just repeat step 3.

The [install page](https://vagaxcore.thales-salata.dev/) (in Portuguese) opens on the steps for your system.

<details>
<summary><strong>The system blocked the file</strong></summary>

The warning appears because the file came from the internet and has no paid signature.

- **Windows:** click **More info**, then **Run anyway**.
- **macOS:** in **System Settings > Privacy & Security**, click **Open Anyway**.

</details>

<details>
<summary><strong>Which resumes work?</strong></summary>

PDF with selectable text, Word (`.docx`), TXT, or Markdown. Scanned-image and password-protected PDFs do not work. If your PDF has columns, review the skills on **Configurar** after importing.

Importing also shows a checklist of what helps or hurts reading the file. Everything happens on your computer.

</details>

### More options

<details>
<summary><strong>Collect jobs automatically every day</strong></summary>

1. Open **Configurar > 5. Agendamento automático**.
2. Choose the frequency and the time.
3. Click **Ativar agendamento**.

Works on Windows, macOS, and Linux. From a terminal:

```bash
# Frequencies: daily, weekdays, every_12h, every_6h, or weekly (with --weekday mon..sun)
uv run vxcore schedule install --frequency daily --time 08:30
uv run vxcore schedule status
uv run vxcore schedule remove
```

</details>

<details>
<summary><strong>Access from your phone (local Wi-Fi or Tailscale)</strong></summary>

By default, VagaXcore binds strictly to `127.0.0.1:7433` (your computer only). To review jobs, update the Kanban board, or edit preferences from your phone:

### Option 1: Same Wi-Fi (local network)

1. Find your computer's local IP address:
   - **Linux / macOS:** `hostname -I` (e.g. `192.168.x.x`)
   - **Windows (PowerShell):** `ipconfig` (`IPv4 Address`)
2. Start the server listening on the LAN:
   ```bash
   uv run vxcore serve --host 0.0.0.0 --port 7433
   ```
3. On your phone (same Wi-Fi), open `http://<COMPUTER-IP>:7433`.
4. If unreachable, check your firewall (`ufw` on Linux or Windows Firewall) for port `7433`. Press `Ctrl+C` when finished.

> **Shared Wi-Fi:** generate a key with `uv run vxcore serve --new-key`, set `require_key_on_lan: true` under `server:` in `data/config.yml`, and open `http://<IP>:7433/?k=<KEY>` once on your phone (HMAC-signed `HttpOnly` cookie valid for 90 days).

### Option 2: Tailscale Serve (recommended away from home, with HTTPS)

1. Keep VagaXcore bound locally to `127.0.0.1:7433`:
   ```bash
   uv run vxcore serve
   ```
2. In another terminal, publish privately to your own devices via [Tailscale Serve](https://tailscale.com/kb/1312/serve):
   ```bash
   tailscale serve --bg 7433
   ```
3. Add the printed hostname to `server.allowed_hosts` in `data/config.yml` (for example `allowed_hosts: ["your-machine.your-tailnet.ts.net"]`) and restart the server (unknown `Host` headers are rejected by default against DNS rebinding).
4. Open the private HTTPS URL on your phone with Tailscale active. To turn it off: `tailscale serve reset`.

</details>

<details>
<summary><strong>How to update to a new release</strong></summary>

From **v0.4.0** on, VagaXcore updates itself. Before replacing any file it verifies the download, copies your data to `data/backups` and, if the new version does not start, goes back to the previous one.

| How you installed | How to update |
| --- | --- |
| **`.zip`** or **Git** | **Atualizar agora** button on **Hoje** or in **Configurar > Atualizações**, or `uv run vxcore update` in a terminal |
| **Python package** | The same button, or `vxcore update` |
| **Docker** | `git pull --ff-only && docker compose up -d --build` in the project folder |

The button only appears on the computer where VagaXcore is installed. On a phone you only see the notice.

> **Coming from a version before v0.4.0?** With Git, run `git pull --ff-only && uv sync`. With the `.zip`, download the new file, extract it to another folder, and copy your old **`data/`** folder into it. This is only needed once.

### Check now

In **Configurar > Atualizações**, click **Verificar agora**, or run `uv run vxcore update --check`.

### Where the notice appears

GitHub is checked at most once every 24 hours, and each place notifies without repeating the others:

- **Hoje screen:** a banner you can hide until the next version. Other screens only show an **Atualizar** badge in the menu (a dot over the gear on phones).
- **Terminal:** at most once a day in `vxcore run`, and always in `vxcore doctor`.
- **System notification:** once per version, after a scheduled collection.
- **GitHub:** choose **Watch > Custom > Releases** or subscribe to `https://github.com/Taresu/vagaxcore/releases.atom`.

### Opt out of automatic update checks

Set `check_updates: false` in `data/config.yml` or export `VAGAXCORE_NO_UPDATE_CHECK=1`. The **Verificar agora** button keeps working.

</details>

<details>
<summary><strong>Install with Git</strong></summary>

1. Install [Git](https://git-scm.com/downloads) and [uv](https://docs.astral.sh/uv/getting-started/installation/), which takes care of Python for you.
2. Download and start:
   ```bash
   git clone https://github.com/Taresu/vagaxcore.git
   cd vagaxcore
   uv sync
   uv run vxcore serve
   ```
3. Open **`http://127.0.0.1:7433`** and set it up in the browser.

**Without `uv`:** with Python 3.12 or newer, create an environment with `python3 -m venv .venv` (on Windows, `py -m venv .venv`), activate it, run `pip install -e .`, then `vxcore serve`.

</details>

<details>
<summary><strong>Install with Docker</strong></summary>

1. Download the project and enter its folder:
   ```bash
   git clone https://github.com/Taresu/vagaxcore.git
   cd vagaxcore
   mkdir -p data
   ```
2. On Linux only, so that you keep owning the `data/` folder:
   ```bash
   export VAGAXCORE_UID=$(id -u) VAGAXCORE_GID=$(id -g)
   ```
3. Start it:
   ```bash
   docker compose up -d --build
   ```
4. Open **`http://127.0.0.1:7433`** and set it up in the browser. To stop, use `docker compose down`.

The container runs without administrator privileges and only accepts connections from your own computer. The image does not include the `boards` and `playwright` extras.

</details>

<details>
<summary><strong>Terminal, tests, and development</strong></summary>

With the project installed through Git:

- **Set up from the terminal** with a fictional resume (replace `tech-junior` with `tech-estagio`, `tech-seguranca` or, with `--pack design-br`, `design-ux-ui`):
  ```bash
  uv run vxcore init --pack tech-br --cv examples/tech-junior/sample_cv.md
  uv run vxcore doctor
  uv run vxcore run
  ```
- **Quick test collection:**
  ```bash
  uv run vxcore run --sources gupy,solides,programathor,meuhome --no-open
  ```
- **Optional extras** ([`python-jobspy`](https://github.com/speedyapply/JobSpy) for Indeed and Glassdoor, [Playwright](https://playwright.dev/python/docs/intro) for dynamic pages):
  ```bash
  uv sync --extra all
  uv run playwright install chromium
  ```
- **Tests:**
  ```bash
  uv sync --extra dev
  uv run ruff check src tests && uv run pytest -v
  ```

`vxcore`, `vagaxcore`, and the former name `vcore` are the same command.

</details>

---

## Why use VagaXcore

### Side-by-side comparison

| Criterion | VagaXcore | Auto-apply bots | Manual spreadsheets | Corporate ATS (Gupy, Workday) |
| --- | --- | --- | --- | --- |
| **Local-first & private** | Yes (100% on your machine) | Usually cloud-hosted | Yes | No (stored on employer servers) |
| **Mass auto-apply** | No (human decisions only) | Yes (high noise and risk) | No | N/A |
| **Requires LinkedIn login / cookie** | No (zero `li_at`) | Often yes | No | Account required per board |
| **Transparent scoring criteria** | Full (`Raio-X do Fit` breakdown) | Low or opaque | Manual | Closed proprietary algorithm |
| **Cost & license** | Free (MIT, open source) | Usually paid | Free | Free for candidates |

### What is an ATS and why it matters

An **ATS** (*Applicant Tracking System*) is the software HR teams and recruiting agencies use to collect resumes, extract text, apply knockout questions, filter profiles by criteria or keywords, and manage high-volume hiring pipelines.

<details>
<summary><strong>Show research on automated screening and ATS platforms in Brazil and worldwide</strong></summary>

Verifiable public research explains why answering noise with more automated spam hurts candidates:

- **Near-universal enterprise adoption ([Jobscan](https://www.jobscan.co/blog/fortune-500-use-applicant-tracking-systems/)):** roughly **97% to 99%** of Fortune 500 companies rely on an ATS (such as Workday, Oracle/Taleo, SAP SuccessFactors, iCIMS, and Greenhouse).
- **Qualified talent screened out ([Harvard Business School & Accenture, 2021](https://www.hbs.edu/faculty/publications/60682)):** **88% of employers** agree automated tools vet out qualified high-skills candidates (and **94%** for middle-skills roles) when resumes do not match exact job criteria.
- **Perceived fairness impact ([Moritz et al., 2026](https://doi.org/10.1016/j.hrmr.2026.101135), *Human Resource Management Review*):** a meta-analysis of **30 studies** (**10,601 participants**, **591 effect sizes**) finds algorithmic hiring reduces perceived procedural justice, trust, and employer attractiveness relative to human evaluation.
- **Language-model screening bias ([Wilson & Caliskan, 2024](https://arxiv.org/abs/2407.20371), *AAAI/ACM AIES*):** across more than **3 million resume-to-job comparisons**, text embedding models favored White-associated names in **85.1%** of cases and female-associated names in **11.1%**, with pronounced intersectional disparities for Black males.
- **Opacity and governance ([Hunkenschroer & Luetge, 2022](https://doi.org/10.1007/s10551-022-05049-6), systematic review of 51 papers; [Raghavan et al., 2020](https://arxiv.org/abs/1906.09208), *ACM FAT\*/FAccT*):** highlight the "black-box" opacity of commercial screening tools and recommend independent auditing and human oversight.
- **ATS platforms in Brazil:** [Gupy](https://www.gupy.io) (absorbed Kenoby), [Sólides](https://solides.com.br/), and [Quickin](https://www.quickin.io/) (all collected via public endpoints by VagaXcore).
- **Global and remote tech ATS platforms:** [Workday](https://www.workday.com), [Greenhouse](https://www.greenhouse.com), [Lever](https://www.lever.co), [Ashby](https://www.ashbyhq.com), [SmartRecruiters](https://www.smartrecruiters.com), [iCIMS](https://www.icims.com), [Oracle Recruiting](https://www.oracle.com/human-capital-management/recruiting/), and SAP SuccessFactors.

Read the full guide and research table in [docs/ATS.en.md](docs/ATS.en.md).

</details>

### What VagaXcore does and does not do

| What it does | What it does not do |
| --- | --- |
| Collects public no-login listings and enriches details with local cache (`fetch_detail()`). | No mass auto-apply or automated application submission. |
| Strips hidden HTML, invisible characters, and prompt-injection text (`posting_guard`). | No dishonest keyword stuffing or fabricated resume skills. |
| Groups identical multi-city postings onto the highest-Fit card (`+N cidade(s)`). | No logged-in LinkedIn cookie scraping (`li_at`). |
| Evaluates **the job for you** (0 to 100) with open rules and editable preferences. | Does not simulate proprietary ATS algorithms or score candidates punitively. |
| Parses selectable-text PDF, DOCX, TXT, and Markdown resumes locally with a readability check. | No built-in OCR for photos or scanned PDFs. |

---

## How it works

1. **Collects** postings from the public sources you chose.
2. **Cleans** text hidden in postings and merges repeated ones, including the same job in several cities.
3. **Filters** by level, work model, contract, and date.
4. **Evaluates** each job with the Fit, from 0 to 100, and explains the score.
5. **Shows** the result on local screens in your browser.

### Project structure and architecture

<details>
<summary><strong>Show the project folders</strong></summary>

```text
vagaxcore/
├── src/vagaxcore/
│   ├── cli.py           # vagaxcore / vxcore CLI: init, doctor, run, serve, update, and schedule
│   ├── pipeline.py      # Orchestration: collect, posting_guard, dedup, filter, Fit, and render
│   ├── core/            # Config, cache, filelock, posting_guard, freshness, health, plugins, scheduler
│   ├── sources/         # No-login public collectors, BYOK linkedin_posts, modality, employer_page
│   ├── scoring/         # Level-parameterized Fit engine (0 to 100), scorer.py, and semantic.py
│   ├── onboarding/      # Local CV parser (.pdf/.docx/.txt/.md) and vxcore init wizard
│   └── web/             # Hardened Flask server, static CSS/JS, and 5 screen templates
├── packs/
│   ├── tech-br.yml      # Curated PT/EN Technology and Cybersecurity pack
│   └── design-br.yml    # Curated PT/EN Design pack (UX/UI, Graphic, Branding, Motion, Research)
├── examples/            # Fictional personas: tech-junior, tech-estagio, tech-seguranca, design-ux-ui
├── docs/                # ATS.md, DESIGN.md, SCHEMAS.md, SOURCES_NOTES.md, icons, and screenshots
├── tests/               # pytest suite: scoring, security, sources, setup, and plugins
├── iniciar-windows.bat  # Double-click starter script for Windows .zip users
├── iniciar-mac.command  # Double-click launcher for macOS
├── iniciar-mac-linux.sh # Terminal quick start for macOS and Linux
├── site/                # Download page (published with cloudflare/ and wrangler.jsonc)
├── Dockerfile           # Optional isolated image (non-root, read_only)
├── docker-compose.yml   # Local container execution bound to 127.0.0.1:7433
└── data/                # Created at runtime (gitignored): profile, jobs, and applications
```

</details>

### Transparent Fit breakdown (0 to 100)

The **Fit score** evaluates **each job for the candidate** using real evidence recorded in `data/candidate_profile.yml`, with no opaque bonuses and no claim of simulating closed ATS algorithms:

<details>
<summary><strong>Show the four criteria and their weights</strong></summary>

| Dimension | Weight | What it evaluates |
| --- | --- | --- |
| **Requirements** | 0 to 45 | Share of recognized technical terms in the posting backed by evidence in your profile (smoothed for short postings). |
| **Area / Track** | 0 to 20 | Match between posting title/scope and target roles (explicit `fullstack` titles take priority; Portuguese gender inflections are normalized). |
| **Location** | 0 to 20 | Geographic priority configured by city/metro area, state, remote work, or out-of-region roles. |
| **Level / Seniority** | 0 to 15 | Alignment with your selected levels (`internship`, `trainee`, `junior`, `mid`, and/or `senior`), awarding 15/15 to any level enabled in your preferences. |

</details>

You can also filter by **preferred work model** (`remote`, `hybrid`, `on-site`, or `any`) and **contract type** (`internship`, `trainee`, `CLT`, `PJ`, or `any`). Postings that omit those fields stay visible to avoid false negatives.

### Public sources, seniority modes, and Tech BR pack

<details>
<summary><strong>Show sources, test personas, and packs</strong></summary>

- **Public no-login sources:** Gupy portal API, [Sólides official public candidate MCP](https://solides.com.br/lp/mcp-solides-vagas/), Quickin (incremental sitemap and JSON-LD), LinkedIn public guest search, Catho, Indeed BR and Glassdoor (via [`python-jobspy`](https://github.com/speedyapply/JobSpy)), ProgramaThor, Trampos.co, and MeuHome. Technical notes live in [docs/SOURCES_NOTES.md](docs/SOURCES_NOTES.md).
- **Cached detail enrichment:** `fetch_detail()` fetches extra details from Gupy, Sólides, and Catho (allowlisted domains only) and persists them in `data/cache/job_details_cache.json`.
- **`+ Analisar vaga avulsa` (external jobs):** on **Hoje** and **Vagas**, paste any posting from WhatsApp, referrals, or LinkedIn to inspect its Fit (0 to 100), covered terms, gaps, `scope_alerts`, and neutral badges locally, optionally saving it to `data/manual_jobs.json` and the Kanban board.
- **Optional BYOK discovery (`.env`):** public LinkedIn hiring posts (`linkedin_posts`) using your own Tavily, Serper, or Brave API key.
- **4 fictional sample personas ready to test:**
  - **Graduated / Junior** (`examples/tech-junior/`): backend/fullstack junior in São Paulo.
  - **Internship** (`examples/tech-estagio/`): `only_internships: true`, inverted curve, and Gupy `vacancy_type_internship` sweep.
  - **Information Security / Cybersecurity** (`examples/tech-seguranca/`): automatic `query_tiers: ["security"]` routing covering SOC/Blue Team, CSIRT, AppSec, DevSecOps, Pentest/Red Team, Cloud Security, Vulnerability Management, IAM, GRC, and Network Security.
  - **UX/UI & Graphic Design** (`examples/design-ux-ui/`): powered by `packs/design-br.yml` (Belo Horizonte / Remote), covering UX/UI, Product Design, Graphic/Visual, Branding, Motion/3D, Social Media, and UX Research.
- **Included domain packs (`packs/`):**
  - **`tech-br.yml`:** over 500 skills (550+ including certifications) across 8 Tech and Cybersecurity tracks covering AWS/Azure/GCP/Oracle, AI and AI Agents (MCP, RAG, LLMs, vector databases), Microsoft Office/Excel/Power Platform, frameworks and documentation, plus `ambiguous_terms`, `scope_alerts` (general IT support, sales/social media, admin/SAC), and neutral badges (**`Plantão / Escala`**, **`Possui teste técnico`**, **`Exige CNH / Viagens`**).
  - **`design-br.yml`:** PT/EN synonyms across 6 design tracks (Figma, Adobe Creative Cloud, Design Systems, Branding, Motion, Research), `meuhome.areas: ["Design"]`, `programathor` disabled by default, exclusions for common false positives (beauty/lash/nail/eyebrow, interior, and fashion design), scope-creep alerts (`scope_alerts` for social media/metrics, copy/scripts, and video capture/editing), and a neutral **`Pede portfólio`** badge that never lowers Fit.

</details>

### Customize or fork it

Released under the **MIT** license, VagaXcore is designed to adapt cleanly:

- **Local adjustments:** edit from the **Configurar** screen or directly in `data/config.yml` and `data/candidate_profile.yml`.
- **Custom search rules or non-tech fields:** click **Fork** on GitHub or publish a separate plugin/pack using the official extension points (`entry_points` and hooks in [docs/SCHEMAS.md](docs/SCHEMAS.md)).
- Pull Requests that benefit other job seekers are welcome (see [CONTRIBUTING.md](CONTRIBUTING.md)).

### Optional AI-agent workflow

VagaXcore runs completely standalone from the terminal and browser. When opened with coding agents such as Claude Code, Codex, or Antigravity, [AGENTS.md](AGENTS.md) and [CLAUDE.md](CLAUDE.md) guide the agent to keep `data/candidate_profile.yml` truthful without fabricating skills or exposing `data/` or `.env`.

### Security and privacy

<details>
<summary><strong>Show the protections in detail</strong></summary>

- **Local-only by default:** binds strictly to `127.0.0.1:7433` (zero network exposure).
- **Hardened headers:** `X-Robots-Tag: noindex`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `CSP: frame-ancestors 'self'`, and `Cache-Control: no-store` on `/api/` routes.
- **Posting sanitization (`posting_guard`):** strips hidden HTML, comments, invisible obfuscation Unicode characters, and explicit prompt-injection directives before scoring and rendering.
- **XSS, upload, and SSRF protection:** URLs restricted to `http://`/`https://`, HTML-escaped descriptions before highlighting, resume uploads mapped to fixed temporary filenames (5 MB limit), and optional `--resolve-employer` blocking internal/reserved hosts and IPs.
- **Private remote access & CSRF:** supports [Tailscale Serve](https://tailscale.com/kb/1312/serve) with HMAC-signed cookies, rate limiting, and `Origin` / `Sec-Fetch-Site` checks.
- **Reliable persistence:** atomic UTF-8 writes and cross-platform locking via [`filelock`](https://py-filelock.readthedocs.io/en/latest/).

</details>

---

## Frequently asked questions (FAQ)

<details>
<summary><strong>What is VagaXcore?</strong></summary>

VagaXcore is a free, open-source (MIT), local-first job aggregator and transparent triage tool. It gathers public openings, computes an explainable Fit score (0 to 100) comparing each job against your resume, and provides a local Kanban tracker without uploading your data to third-party servers.

</details>

<details>
<summary><strong>What is an ATS (Applicant Tracking System)?</strong></summary>

An ATS (*Applicant Tracking System*) is software companies use to receive resumes, extract text, run knockout questions, and filter or rank high-volume applications, such as Gupy, Sólides, Quickin, Workday, and Greenhouse. Read the full definition and verified research summary in [docs/ATS.en.md](docs/ATS.en.md).

</details>

<details>
<summary><strong>Does VagaXcore upload my resume to any external server?</strong></summary>

No. Everything runs locally on your computer (or inside your own Docker container), and personal files stay exclusively inside the gitignored `data/` folder. Outbound requests only read the configured public job sources (or your optional BYOK search provider if explicitly enabled in `.env`).

</details>

<details>
<summary><strong>Does VagaXcore do mass auto-apply or require my LinkedIn login?</strong></summary>

No. Mass auto-apply bots and logged-in LinkedIn cookie scraping (`li_at`) are intentionally excluded to avoid spam and protect your account. LinkedIn collection uses public guest pages only, and every application decision remains strictly human.

</details>

<details>
<summary><strong>Does the Fit score (0 to 100) simulate Gupy or another proprietary ATS?</strong></summary>

No. It is neither a simulator of closed ATS algorithms nor a punitive candidate score. It flips the lens into transparent local triage evaluating whether a **job fits you**, combining Requirements (/45), Area (/20), Location (/20), and Level (/15).

</details>

<details>
<summary><strong>Which resume formats are supported? Does it work with scanned PDFs?</strong></summary>

VagaXcore accepts selectable-text PDF, Word (`.docx`), TXT, and Markdown (`.md`) files. There is no built-in OCR: photos, PNG/JPG images, and scanned PDFs require local OCR and text review before import. Encrypted or corrupt PDFs are rejected without overwriting existing data.

</details>

<details>
<summary><strong>Do I need to know how to code or edit YAML to get started?</strong></summary>

No. Download the file, open the launcher for your system, and set everything up in the browser, as shown in [Getting started](#getting-started). On Linux, opening the launcher takes a single terminal command.

</details>

<details>
<summary><strong>Can I adapt VagaXcore for professions outside Tech?</strong></summary>

Yes. VagaXcore is MIT-licensed and decoupled via domain packs (`packs/`), versioned schemas, and `entry_points`. You can fork the repository to customize filters and synonyms for any field, or publish a standalone pack documented in [docs/SCHEMAS.md](docs/SCHEMAS.md).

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
