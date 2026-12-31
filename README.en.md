<div align="center">

<img src="src/vagaxcore/web/static/favicon.svg" width="88" height="88" alt="VagaXcore logo">

# VagaXcore

</div>

**VagaXcore** (*Vaga Score* + *Vagas Core*) is a free, **open-source, local-first job aggregator** for Brazil. It gathers postings from several job boards, shows how well each one matches your resume, and tracks your applications on a **Kanban** board. Everything runs on your computer, with no mandatory login and no automatic applications.

Spend your time on the jobs that make sense for you, and understand why the others do not.

Companies use an **ATS** (applicant tracking system) to organize candidates. VagaXcore is like an ATS on your side: it gathers the jobs, shows how well each one matches you, and tracks your applications. It does not simulate any company's ATS, and no job board earns points just for being that board.

<div align="center">

[![CI](https://github.com/Taresu/vagaxcore/actions/workflows/ci.yml/badge.svg)](https://github.com/Taresu/vagaxcore/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/Taresu/vagaxcore?color=0f766e&label=Release)](https://github.com/Taresu/vagaxcore/releases/latest) [![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-teal.svg)](LICENSE) [![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB.svg)](https://www.python.org/downloads/)

### Why your data stays with you

A resume brings together your name, phone, email, and work history, and people looking for a job hand it to many companies and platforms without knowing how each one stores it.

In 2025, two researchers got into the system of a McDonald's hiring chatbot with `123456` as both username and password. With a second flaw, they [reported access to data from more than 64 million applications](https://ian.sh/mcdonalds). The vendor [fixed it within a few hours and disputes the scale](https://www.paradox.ai/blog/responsible-security-update): it says most records had no personal data, that only five people had information viewed, and that nothing leaked.

That is why VagaXcore is *local-first*, which means it keeps everything on your computer: we have no server full of resumes for someone to break into. This does not solve everything. Your computer still needs care, and what you send when you apply stays with the company.

### [Explore and install](https://vagaxcore.thales-salata.dev/)

Available for Windows, macOS, and Linux (page in Portuguese)

---

[Overview](#overview) · [Install](#getting-started) · [Why use it](#why-use-vagaxcore) · [How it works](#how-it-works) · [Development](#development) · [Security](#security-and-privacy) · [FAQ](#frequently-asked-questions-faq) · [How to help](#how-to-help)

[Leia em português](README.md)

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/telas/hoje-escuro.webp">
  <img src="site/telas/hoje.webp" alt="VagaXcore Hoje (Today) screen: the day's jobs sorted by Fit (0 to 100), with deadline, posting date, and Gupy and LinkedIn shortcuts">
</picture>

## Overview

Searching for a job or internship already demands enough time, planning, and energy. In the era of AI agents, that friction escalated sharply: employers filter high volumes through **ATS** software, while job boards fill up with mass-generated automated applications.

**VagaXcore** helps you **separate signal from noise** without adding to the spam: it gathers public listings from **Gupy, Sólides, Quickin, LinkedIn public guest search, Catho, Indeed, Glassdoor, ProgramaThor, Trampos.co, and MeuHome**, removes text hidden in postings, compares the requirements with your resume, and keeps your applications organized.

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

### Where each point comes from

Open the **Nota detalhada** (Detailed score) of any job to see the four criteria, what your profile is missing, and warnings such as scope creep. The app's screens are in Portuguese.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/telas/raio-x-escuro.webp">
  <img src="site/telas/raio-x.webp" alt="Detailed score of a job: requirements 45 of 45, area 20 of 20, location 20 of 20, level 15 of 15, and a scope-creep warning about IT support">
</picture>

The [website](https://vagaxcore.thales-salata.dev/) (in Portuguese) has a simplified interactive example: mark what you know and watch the score change. It uses only six terms and assumes an ideal area, city, and level, which also change the score in the app.

### The 5 local screens

| Screen | What it provides |
| --- | --- |
| <img src="docs/icons/hoje.svg" width="16" height="16" alt="" align="absmiddle"> **Hoje** | Strategic Top 10 curation with selection reasons (`Por que está em Hoje`), source health alerts, and platform-grouped manual search shortcuts. |
| <img src="docs/icons/vagas.svg" width="16" height="16" alt="" align="absmiddle"> **Vagas** | Full listing with automatic default filters from saved preferences, optional strict mode, level, track, work model, contract, Fit band, English and scope-creep filters, `+N cidade(s)` multi-city badges, **Prioridade de ação** sorting, and the **Nota detalhada** (Detailed score) modal. **+ Analisar vaga avulsa** also accepts `.pdf`, `.docx`, `.txt`, or `.md`. |
| <img src="docs/icons/candidaturas.svg" width="16" height="16" alt="" align="absmiddle"> **Candidaturas** | Horizontal local Kanban board (`Salvas`, `Prioridade`, `Candidatada`, `Entrevista`, `Proposta`, `Recusada`, `Arquivada`) with drag-and-drop (with Undo), search, filters, detail modal, deadlines, notes, and funnel calibration. |
| <img src="docs/icons/mercado.svg" width="16" height="16" alt="" align="absmiddle"> **Mercado** | Aggregated skill gaps ("O que suas vagas mais pedem", what your jobs ask for most), track distribution, work-model breakdown, Fit bands, source coverage, and triage drop reasons. |
| <img src="docs/icons/configurar.svg" width="16" height="16" alt="" align="absmiddle"> **Configurar** | Internal tabs (**Perfil e busca**, **Sistema e coleta**, **Sobre e atualizações**) with two interchangeable paths (**Subir currículo (CV)** or **Escolher opções pelo sistema**), English/Excel levels, strict collection mode, sources, scheduling, updates, and **Aparência e cores** (12 dark/light palettes). Opens by itself the first time. |

In initial setup, **Sua área** defines the search scope; **Especialidade que mais interessa** (the specialty you are most interested in) adjusts the Fit. It means interest, not mastery: no experience in it is required. For example, Design with UX/UI still searches graphic design, branding, video, social media, and UX research jobs. The preferred specialty can receive 20 area points; others receive 10 and remain listed, subject to the other filters. Selecting an area does not add skills to a resume.

<details>
<summary><strong>View more screens (Applications, Market, Settings, and Appearance)</strong></summary>

**Candidaturas (Applications):** the stage, deadline, and notes of each application, kept on your machine.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/telas/candidaturas-escuro.webp">
  <img src="site/telas/candidaturas.webp" alt="Applications Kanban board with the Saved, Priority, Applied, and Interview columns">
</picture>

**Mercado (Market):** what jobs ask for most and you do not have yet, plus the split by track, work model, and Fit.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/telas/mercado-escuro.webp">
  <img src="site/telas/mercado.webp" alt="Market screen with charts of what to study, tracks, work models, and Fit bands">
</picture>

**Configurar (Settings):** upload your resume or choose the options in the browser.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/telas/configurar-escuro.webp">
  <img src="site/telas/configurar.webp" alt="Settings screen with the options to upload a resume or choose the options by hand">
</picture>

**Aparência (Appearance):** 12 color palettes, in the light or dark theme.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/telas/aparencia-escuro.webp">
  <img src="site/telas/aparencia.webp" alt="System tab with the theme selector and the 12 color palettes">
</picture>

</details>

> **Screenshot data:** every screenshot uses 100% fictional demo data (`Alex Silva`, illustrative companies and URLs).
>
> **Compatibility:** tested in real-world use on **Linux Mint 22.3** (with or without Docker) and **Windows 11**. On **Ubuntu 24.04**, **Windows**, and **macOS**, the test suite, installation, and updates run in CI. Other Linux distributions are expected to work as well.

---

## Getting started

### From the website

[**vagaxcore.thales-salata.dev**](https://vagaxcore.thales-salata.dev/) has the download, the steps for each system, and an explanation of how it all works (in Portuguese).

> The first time you open it, **Windows** and **macOS** may show a warning, because the file came from the internet and has no paid signature. On Windows, click **More info** and **Run anyway**. On macOS, go to **System Settings > Privacy & Security** and click **Open Anyway**.

### From the terminal

With [Git](https://git-scm.com/downloads) and [uv](https://docs.astral.sh/uv/getting-started/installation/), which also takes care of Python:

```bash
git clone https://github.com/Taresu/vagaxcore.git
cd vagaxcore
uv sync
uv run vxcore serve
```

Open **`http://127.0.0.1:7433`**. The first time, the **Configurar** screen asks for your field, resume, and preferences. The interface is in Portuguese.

<details>
<summary><strong>Python without <code>uv</code></strong></summary>

With Python 3.12 or newer, create an environment with `python3 -m venv .venv` (on Windows, `py -m venv .venv`), activate it, run `pip install -e .`, and then `vxcore serve`.

</details>

<details>
<summary><strong>Docker</strong></summary>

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

The container runs without administrator privileges and only accepts connections from your own computer, which is why it opens without a key. If you open the port to the network or use `docker run`, see the `VAGAXCORE_TRUST_CONTAINER_GATEWAY` option in [`docker-compose.yml`](docker-compose.yml): without it, every access asks for the key stored in `data/.access_key`. The image does not include the `boards` and `playwright` extras.

</details>

<details>
<summary><strong>Set up and search without opening the browser</strong></summary>

```bash
uv run vxcore init --pack tech-br --cv examples/tech-junior/sample_cv.md
uv run vxcore doctor
uv run vxcore run
```

The example uses a fictional resume. Replace `tech-junior` with `tech-estagio`, `tech-seguranca`, or, with `--pack design-br`, `design-ux-ui`.

`vxcore` and `vagaxcore` are the same command.

</details>

### Day to day

<details>
<summary><strong>Which resumes work?</strong></summary>

PDF with selectable text, Word (`.docx`), TXT, or Markdown. Scanned-image and password-protected PDFs do not work. If your PDF has columns, review the skills on **Configurar** after importing.

Importing also shows a checklist of what helps or hurts reading the file. Everything happens on your computer.

</details>

<details>
<summary><strong>Collect jobs automatically every day</strong></summary>

1. Open **Configurar > Sistema e coleta > Agendamento automático**.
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

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/telas/hoje-celular-escuro.webp">
  <img src="site/telas/hoje-celular.webp" width="260" alt="Hoje (Today) screen on a phone">
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/telas/candidaturas-celular-escuro.webp">
  <img src="site/telas/candidaturas-celular.webp" width="260" alt="Candidaturas (Applications) screen on a phone">
</picture>

</div>

By default, VagaXcore binds strictly to `127.0.0.1:7433` (your computer only). To review jobs, update the Kanban board, or edit preferences from your phone:

### Option 1: Same Wi-Fi (local network)

1. Find your computer's local IP address:
   - **Linux / macOS:** `hostname -I` (e.g. `192.168.x.x`)
   - **Windows (PowerShell):** `ipconfig` (`IPv4 Address`)
2. Start the server listening on the LAN:
   ```bash
   uv run vxcore serve --host 0.0.0.0 --port 7433
   ```
3. On the computer, open **Configurar > Sistema e coleta** and generate a pairing code (valid for 5 minutes, single use). On your phone (same Wi-Fi), open `http://<COMPUTER-IP>:7433/parear` and type the code. The phone then stays allowed for 90 days through an HMAC-signed `HttpOnly` cookie. The **Desconectar todos os aparelhos** button on the same screen removes access from every device at once.
4. If unreachable, check your firewall (`ufw` on Linux or Windows Firewall) for port `7433`. Press `Ctrl+C` when finished.

> **Access key:** by default, other devices always need the key, because anyone on the same Wi-Fi could otherwise open your profile and applications. The key stays on the computer. If it has no browser to generate a code, `uv run vxcore serve --new-key` prints a link with the key. To turn the requirement off on a network only you use, set `require_key_on_lan: false` under `server:` in `data/config.yml`. When other devices can connect, VagaXcore serves them with [Waitress](https://docs.pylonsproject.org/projects/waitress/) instead of Flask's development server.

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
4. With Tailscale active, open `https://<your-domain>/parear` on your phone and type the code generated in **Configurar > Sistema e coleta**. To turn it off: `tailscale serve reset`.

</details>

<details>
<summary><strong>How to update to a new release</strong></summary>

From **v0.4.0** on, VagaXcore updates itself. Before replacing any file it checks the downloaded file against the SHA-256 that GitHub reports and, in versions that ship the author's public key, against a minisign signature made outside GitHub (if anything does not match, nothing changes; in Git installs, Git itself does the checking), copies your data to `data/backups` and, if the new version does not start, goes back to the previous one.

| How you installed | How to update |
| --- | --- |
| **`.zip`** or **Git** | **Atualizar agora** button on **Hoje** or in **Configurar > Sobre e atualizações**, or `uv run vxcore update` in a terminal |
| **Python package** | The same button, or `vxcore update` |
| **Docker** | `git pull --ff-only && docker compose up -d --build` in the project folder |

The button only appears on the computer where VagaXcore is installed. On a phone you only see the notice.

> **Coming from a version before v0.4.0?** With Git, run `git pull --ff-only && uv sync`. With the `.zip`, download the new file, extract it to another folder, and copy your old **`data/`** folder into it. This is only needed once.

### Check now

In **Configurar > Sobre e atualizações**, click **Verificar agora**, or run `uv run vxcore update --check`.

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
<summary><strong>How to uninstall</strong></summary>

If you turned on scheduled searches, open **Configurar > Sistema e coleta** and click **Desativar** first. Otherwise the schedule stays in the system. Then:

| How you installed | What to do |
| --- | --- |
| **Windows installer** | In **Settings > Apps > Installed apps**, uninstall **VagaXcore**. Your data stays in `%LOCALAPPDATA%\VagaXcore` |
| **`.zip`** or **Git** | Close VagaXcore and delete its folder, which includes your data |
| **Python package** | `pip uninstall vagaxcore` (or `uv pip uninstall vagaxcore`). Your data stays in the `data/` folder where you ran the command |
| **Docker** | `docker compose down --rmi local` in the project folder, then delete the folder |

Your resume, jobs, and applications are in the **`data/`** folder. Copy it first if you want to keep them. To erase everything, also delete what is left of the folder. Nothing is kept on a project server.

</details>

### Development

```bash
uv sync --extra dev
uv run ruff check src tests && uv run pytest -v
uv run vxcore run --sources gupy,solides,programathor,meuhome --no-open  # quick collection
```

For Indeed and Glassdoor ([`python-jobspy`](https://github.com/speedyapply/JobSpy)) and dynamic pages ([Playwright](https://playwright.dev/python/docs/intro)), run `uv sync --extra all` and `uv run playwright install chromium`.

The contribution workflow is in [CONTRIBUTING.md](CONTRIBUTING.md), and the extension points are in [docs/SCHEMAS.md](docs/SCHEMAS.md).

---

## Why use VagaXcore

### Side-by-side comparison

| Criterion | VagaXcore | Auto-apply bots | Manual spreadsheets | Corporate ATS (Gupy, Workday) |
| --- | --- | --- | --- | --- |
| **Local-first & private** | Yes (100% on your machine) | Usually cloud-hosted | Yes | No (stored on employer servers) |
| **Mass auto-apply** | No (human decisions only) | Yes (high noise and risk) | No | N/A |
| **Requires LinkedIn login / cookie** | No (zero `li_at`) | Often yes | No | Account required per board |
| **Transparent scoring criteria** | Full (`Nota detalhada` breakdown) | Low or opaque | Manual | Closed proprietary algorithm |
| **Cost & license** | Free (AGPL-3.0, open source) | Usually paid | Free | Free for candidates |

### What is an ATS and why it matters

An **ATS** (*Applicant Tracking System*) is the software HR teams and recruiting agencies use to collect resumes, extract text, apply knockout questions, filter profiles by criteria or keywords, and manage high-volume hiring pipelines.

> **65% of hires made on Gupy, a major Brazilian ATS, come from the first 10 resumes ranked by its AI**, according to the [company itself](https://www.gupy.io/blog/gaia-inteligencia-artificial-gupy).
>
> Nobody has to reject you: it is enough for the reading to stop before your resume. Recruiters see the reason for each position. We found no Gupy page showing it to the applicants. Being outside the first 10 does not mean you are wrong for the job: with many applicants, qualified people are left out too. The figure comes with no method or sample, and may also mean the order gets it right. See [what being at the top means](docs/ATS.en.md#what-being-at-the-top-means).

**One resume does not fit every platform.** On Gupy, the profile resume is the same for every job and is part of the AI ranking. The Apresente-se text changes with each job, is [not evaluated by the AI](<https://suporte-candidatos.gupy.io/s/article/Como-personalizar-sua-candidatura?language=pt_BR>), and goes to HR. Nobody can tell from the outside what weighed in each decision, so take care of both. See [how to prepare each field](docs/ATS.en.md#each-platform-asks-for-different-things-prepare-each-one).

<details>
<summary><strong>Show research on automated screening and ATS platforms in Brazil and worldwide</strong></summary>

Peer-reviewed studies, read in full:

- **People follow biased AI ([Wilson, Sim, Gueorguieva & Caliskan, 2025](https://doi.org/10.1609/aies.v8i3.36749), *AAAI/ACM AIES*):** in an experiment with **528 people**, those given suggestions from an AI with a racial preference followed it up to **90%** of the time. Without AI, their choices were equal across groups.
- **Less viewing time with AI recommendations ([Wilson and colleagues, 2026](https://doi.org/10.1145/3805689.3812381), *ACM FAccT*):** a reanalysis of the **same 2025 experiment** found an association between recommendations and less time viewing resumes. The no-AI condition always came first; practice with the task may explain part of the difference. This is neither independent confirmation nor proof that AI alone caused the difference. Figures and page references are in [docs/ATS.en.md](docs/ATS.en.md).
- **Language-model screening bias ([Wilson & Caliskan, 2024](https://doi.org/10.1609/aies.v7i1.31748), *AAAI/ACM AIES*):** based on more than **3 million resume-to-job comparisons**, **85.1%** of the statistical tests for racial bias in three text embedding models favored White-associated names, with pronounced intersectional disparities for Black males. The result depends on the names: with names of similar frequency in the reference corpus, the pattern reversed.
- **Automation does not remove bias ([Köchling & Wehner, 2020](https://doi.org/10.1007/s40685-020-00134-w), *Business Research*):** a review of **36 articles**, mostly non-empirical, on discrimination and fairness in algorithmic HR decisions. It discusses data risks and recommends transparency and human auditing; it does not calculate an overall ATS rejection rate.
- **Little transparency from vendors ([Raghavan, Barocas, Kleinberg & Levy, 2020](https://doi.org/10.1145/3351095.3372828), *ACM FAT\**):** reviewing **18 vendors** of algorithmic pre-employment assessments, the authors found little public information on how the tools are validated and tested for bias.
- **ATS platforms in Brazil:** [Gupy](https://www.gupy.io) (absorbed Kenoby), [Sólides](https://solides.com.br/), and [Quickin](https://www.quickin.io/) (all collected via public endpoints by VagaXcore).
- **Global and remote tech ATS platforms:** [Workday](https://www.workday.com), [Greenhouse](https://www.greenhouse.com), [Lever](https://www.lever.co), [Ashby](https://www.ashbyhq.com), [SmartRecruiters](https://www.smartrecruiters.com), [iCIMS](https://www.icims.com), [Oracle Recruiting](https://www.oracle.com/human-capital-management/recruiting/), and SAP SuccessFactors.

Read the full guide and research table in [docs/ATS.en.md](docs/ATS.en.md). This and other guides are also [on the website, with search](https://vagaxcore.thales-salata.dev/guias/) (in Portuguese).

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

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#0f766e", "primaryTextColor": "#ffffff", "primaryBorderColor": "#0d5d56", "lineColor": "#64748b"}}}%%
flowchart LR
    A[Collection] --> B[Cleaning]
    B --> C[Deduplication]
    C --> D[Filters]
    D --> E[Fit]
    E --> F[Screens]
```

1. **Collection** (`sources/`): reads the public sources you chose, without login.
2. **Cleaning** (`posting_guard`): removes hidden text and prompt-injection attempts from postings.
3. **Deduplication:** merges repeated postings, including the same job in several cities.
4. **Filters:** level, work model, contract, and publication date.
5. **Fit** (`scoring/`): a score from 0 to 100, with each criterion explained.
6. **Screens** (`web/`): local pages served by Flask.

The reasons behind the main choices, and what each one costs, are in [docs/DECISOES.en.md](docs/DECISOES.en.md).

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
│   ├── scoring/         # Level-parameterized Fit engine (0 to 100), scorer.py, optional_terms.py, and semantic.py
│   ├── onboarding/      # Local CV parser (.pdf/.docx/.txt/.md) and vxcore init wizard
│   └── web/             # Hardened Flask server, static CSS/JS, local .woff2 fonts, and 5 screen templates
├── packs/
│   ├── tech-br.yml      # Curated PT/EN Technology and Cybersecurity pack
│   └── design-br.yml    # Curated PT/EN Design pack (UX/UI, Graphic, Branding, Motion, Research)
├── examples/            # Fictional personas: tech-junior, tech-estagio, tech-seguranca, design-ux-ui
├── docs/                # ATS.md, VAGAS_ABUSIVAS.md, VAGAS_POR_AREA.md, DESIGN.md, SCHEMAS.md, SOURCES_NOTES.md, TERMOS_DO_SITE.md, icons, and screenshots
├── tests/               # pytest suite: scoring, security, sources, setup, and plugins
├── windows/             # Native launcher (VagaXcore.exe) and Inno Setup installer (VagaXcore-Setup.exe)
├── iniciar-windows.bat  # Double-click starter script for Windows .zip users
├── iniciar-mac.command  # Double-click launcher for macOS
├── iniciar-linux.sh     # Quick start on Linux (iniciar-mac.command uses it too)
├── site/                # Download page (published with cloudflare/ and wrangler.jsonc)
├── Dockerfile           # Optional isolated image (non-root, read_only)
├── docker-compose.yml   # Local container execution bound to 127.0.0.1:7433
└── data/                # Created at runtime (gitignored): profile, jobs, and applications
```

</details>

### Transparent Fit breakdown (0 to 100)

The **Fit score** evaluates **each job for the candidate** using what is recorded in `data/candidate_profile.yml`, with no opaque bonuses and no claim of simulating closed ATS algorithms. It follows fixed rules: the same job and the same profile always get the same score. The `semantic.py` module only looks for concepts recorded in your profile, to avoid discarding a relevant job, and does not change the Fit.

The Fit compares the text of your resume with the text of the job. A low score does not say you are a bad professional: sometimes your resume leaves out something you already do, and sometimes the job asks for too much.

<img src="site/fit/og.png" width="720" alt="Example of the Fit of a Junior Data Analyst job: requirements 30 of 45, area 20 of 20, location 8 of 20, and level 15 of 15, total 73 of 100">

[See this example worked out step by step](https://vagaxcore.thales-salata.dev/fit/#exemplo) (in Portuguese).

<details>
<summary><strong>Show the four criteria and their weights</strong></summary>

| Dimension | Weight | What it evaluates |
| --- | --- | --- |
| **Requirements** | 0 to 45 | Share of the recognized technical terms in the posting that are in your profile (smoothed for short postings). Today this part only compares terms. It does not see whether the job asks for basic or strong knowledge, or where you used each skill. Version 1.1.0 will change that. What the posting marks as a plus or desirable counts half of a requirement; when in doubt, it counts as a requirement. |
| **Area / Track** | 0 to 20 | Match between posting title/scope and target roles (explicit `fullstack` titles take priority; Portuguese gender inflections are normalized). |
| **Location** | 0 to 20 | Geographic priority configured by city/metro area, state, remote work, or out-of-region roles. |
| **Level / Seniority** | 0 to 15 | Alignment with your selected levels (`internship`, `trainee`, `junior`, `mid`, and/or `senior`), awarding 15/15 to any level enabled in your preferences. |

</details>

You can also filter by **preferred work model** (`remote`, `hybrid`, `on-site`, or `any`) and **contract type** (`internship`, `trainee`, `CLT`, `PJ`, or `any`). Postings that omit those fields stay visible to avoid false negatives.

### Public sources, seniority modes, and Tech BR pack

<details>
<summary><strong>Show sources, test personas, and packs</strong></summary>

- **Public no-login sources:** the app uses a board's official candidate channel when there is one that fits the collection, as with Sólides, and public pages or routes for the others. They are: Gupy portal API ([Gupy's official MCP](https://candidatos.gupy.io/ia-para-pessoas-candidatas) is meant for AI assistants, and the app does not use it), [Sólides official public candidate MCP](https://solides.com.br/lp/mcp-solides-vagas/), Quickin (incremental sitemap and JSON-LD), LinkedIn public guest search, Catho, Indeed BR and Glassdoor (via [`python-jobspy`](https://github.com/speedyapply/JobSpy)), ProgramaThor, Trampos.co, and MeuHome. Technical notes live in [docs/SOURCES_NOTES.md](docs/SOURCES_NOTES.md).
- **Cached detail enrichment:** `fetch_detail()` fetches full details from Gupy, Sólides, Catho, LinkedIn public, MeuHome, and ProgramaThor (allowlisted domains only, default budget of `120` details per run, safe stop on 429/999) and persists them in `data/cache/job_details_cache.json`. When a board still omits full text, **Vagas** provides a direct **Ler no site ↗** link.
- **`+ Analisar vaga avulsa` (external jobs):** on **Hoje** and **Vagas**, paste any posting from WhatsApp, referrals, or LinkedIn to inspect its Fit (0 to 100), covered terms, gaps, `scope_alerts`, and neutral badges locally, optionally saving it to `data/manual_jobs.json` and the Kanban board. To take an external job off the list, use **Excluir** on **Vagas**.
- **Optional BYOK discovery (`.env`):** public LinkedIn hiring posts (`linkedin_posts`) using your own Tavily, Serper, or Brave API key.
- **4 fictional sample personas ready to test:**
  - **Graduated / Junior** (`examples/tech-junior/`): backend/fullstack junior in São Paulo.
  - **Internship** (`examples/tech-estagio/`): `only_internships: true`, inverted curve, and Gupy `vacancy_type_internship` sweep.
  - **Information Security / Cybersecurity** (`examples/tech-seguranca/`): automatic `query_tiers: ["security"]` routing covering SOC/Blue Team, CSIRT, AppSec, DevSecOps, Pentest/Red Team, Cloud Security, Vulnerability Management, IAM, GRC, and Network Security.
  - **UX/UI & Graphic Design** (`examples/design-ux-ui/`): powered by `packs/design-br.yml` (Belo Horizonte / Remote), covering UX/UI, Product Design, Graphic/Visual, Branding, Motion/3D, Social Media, and UX Research.
- **Included domain packs (`packs/`):**
  - **`tech-br.yml`:** over 500 skills (550+ including certifications) across 8 Tech and Cybersecurity tracks covering AWS/Azure/GCP/Oracle, AI and AI Agents (MCP, RAG, LLMs, vector databases), Microsoft Office/Excel/Power Platform, frameworks and documentation, plus `ambiguous_terms`, `scope_alerts` (general IT support, sales/social media, admin/SAC), and neutral badges (**`Plantão / Escala`**, **`Possui teste técnico`**, **`Exige CNH / Viagens`**).
  - **`design-br.yml`:** PT/EN synonyms across 6 design tracks (Figma, Adobe Creative Cloud, Design Systems, Branding, Motion, Research), `meuhome.areas: ["Design"]`, `programathor` disabled by default, exclusions for common false positives (beauty/lash/nail/eyebrow, interior, and fashion design), scope-creep alerts (`scope_alerts` for social media/metrics, copy/scripts, and video capture/editing), and a neutral **`Pede portfólio`** badge that never lowers Fit.
  - **Inflated-posting alerts (both packs):** junior or internship roles that ask for experience, **Várias especialidades numa vaga só** (required items that span work of different people or teams, such as Pentest, DevOps, design and frontend), a neutral **Vaga ampla** badge, and the stated pay with its contract type on the card, without changing Fit. Level definitions, rules and calibration are in [`docs/ALERTAS.md`](docs/ALERTAS.md) (Portuguese).

</details>

### Customize or fork it

VagaXcore is designed to adapt cleanly:

- **Local adjustments:** edit from the **Configurar** screen or directly in `data/config.yml` and `data/candidate_profile.yml`.
- **Custom search rules or non-tech fields:** click **Fork** on GitHub or publish a separate plugin/pack using the official extension points (`entry_points` and hooks in [docs/SCHEMAS.md](docs/SCHEMAS.md)).
- Pull Requests that benefit other job seekers are welcome (see [CONTRIBUTING.md](CONTRIBUTING.md)).

### License

Copyright © 2026 Thales Sgarbi Salata.

VagaXcore is free software under the [AGPL-3.0](LICENSE) (`AGPL-3.0-only`), without warranty:

- **Using it is free**, at home or at work, with no obligation. So is modifying it for your own use.
- **Whoever distributes** the program, modified or not, offers the source code under the same license. Selling is allowed, hiding the code is not.
- **Whoever offers a modified version over a network** gives its users access to that version's code.
- **The name and the logo** are not included: a modified version uses its own ([TRADEMARK.md](TRADEMARK.md)).

Up to version 1.0.1, and in the code published before this change, the [MIT license](LICENSES/MIT.txt) applies. Whoever received those versions keeps the rights it gives.

### Optional AI-agent workflow

VagaXcore runs completely standalone from the terminal and browser. When opened with coding agents such as Claude Code, Codex, or Antigravity, [AGENTS.md](AGENTS.md) and [CLAUDE.md](CLAUDE.md) guide the agent to keep `data/candidate_profile.yml` truthful without fabricating skills or exposing `data/` or `.env`.

### Security and privacy

<details>
<summary><strong>Show the protections in detail</strong></summary>

- **Local-only by default:** binds strictly to `127.0.0.1:7433` (zero network exposure).
- **Hardened headers:** `X-Robots-Tag: noindex`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, a CSP that runs only the app's own scripts (`script-src 'self'` with a per-response nonce), and `Cache-Control: no-store` on `/api/` routes.
- **Posting sanitization (`posting_guard`):** strips hidden HTML, comments, invisible obfuscation Unicode characters, and explicit prompt-injection directives before scoring and rendering.
- **XSS, upload, and SSRF protection:** URLs restricted to `http://`/`https://`, HTML-escaped descriptions before highlighting, resume uploads mapped to fixed temporary filenames (5 MB limit), and optional `--resolve-employer` blocking internal/reserved hosts and IPs.
- **Private remote access & CSRF:** supports [Tailscale Serve](https://tailscale.com/kb/1312/serve) with HMAC-signed cookies, rate limiting, and `Origin` / `Sec-Fetch-Site` checks.
- **Reliable persistence:** atomic UTF-8 writes and cross-platform locking via [`filelock`](https://py-filelock.readthedocs.io/en/latest/).

</details>

- **Code signing:** `VagaXcore.exe` and the Windows installer are not code-signed (Authenticode) yet, so SmartScreen may warn before the first run. Signing them is a future step: SignPath's free program for open source reviews a project's reputation and did not accept VagaXcore for now, because it is new and still little known. You can [help change that](#how-to-help). From 1.0.0 on, the updater only installs releases signed with the author's minisign key, which is kept outside GitHub. SHA-256 alone catches a damaged download, but not a release published by someone who broke into the account. See build, privacy, and team role details in the [Code signing policy](SECURITY.md#code-signing-policy).

---

## Frequently asked questions (FAQ)

<details>
<summary><strong>What is VagaXcore?</strong></summary>

VagaXcore is a free, open-source (AGPL-3.0), local-first job aggregator and transparent triage tool. It gathers public openings, computes an explainable Fit score (0 to 100) comparing each job against your resume, and provides a local Kanban tracker without uploading your data to third-party servers.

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
<summary><strong>Can I adapt VagaXcore for professions outside Tech?</strong></summary>

Yes. VagaXcore is open source (AGPL-3.0) and decoupled via domain packs (`packs/`), versioned schemas, and `entry_points`. You can fork the repository to customize filters and synonyms for any field, or publish a standalone pack documented in [docs/SCHEMAS.md](docs/SCHEMAS.md).

</details>

---

## How to help

VagaXcore is free, open source, and maintained by one person, with a lot of time and dedication. If it helped you, these gestures help the project too:

- **Leave a star** on the [repository](https://github.com/Taresu/vagaxcore). It takes one click and helps other people find the project.
- **Share** the [website](https://vagaxcore.thales-salata.dev/) with people looking for a job: friends, groups, communities, and social networks such as [LinkedIn](https://www.linkedin.com/sharing/share-offsite/?url=https%3A%2F%2Fvagaxcore.thales-salata.dev%2F).
- **Tell us what did not work** or suggest an improvement in the [Issues](https://github.com/Taresu/vagaxcore/issues). Do not include your resume or personal data.
- **Contribute** code, text, or terms from your field, following [CONTRIBUTING.md](CONTRIBUTING.md).

A better-known project also has a better chance of getting free signing for its Windows files. The options reviewed are in [SECURITY.md](SECURITY.md#options-for-signing-the-windows-files).

### Other initiatives for finding jobs

- **[velrino/jobs](https://github.com/velrino/jobs):** technology jobs in Brazil, Latin America, and worldwide, published as GitHub Issues, with filters by role, level, work arrangement, and region. Check the original link to see if the job is still open.

Know another free and open initiative? Suggest it in the [Issues](https://github.com/Taresu/vagaxcore/issues).

---

## Reference documentation & credits

- [docs/ATS.en.md](docs/ATS.en.md): what an ATS is, verified studies, meta-analyses, statistics, and real-world platforms.
- [CHANGELOG.md](CHANGELOG.md): release history (SemVer).
- [docs/ROADMAP.md](docs/ROADMAP.md): what comes in the next version and what is under study, in Portuguese, also [on the website](https://vagaxcore.thales-salata.dev/roadmap/).
- [docs/DESIGN.md](docs/DESIGN.md): conceptual identity, brand mark, color system, and visual guidelines.
- [docs/SCHEMAS.md](docs/SCHEMAS.md): versioned schemas (`config.yml`, `jobs.json`), plugins (`entry_points`), and extension hooks.
- [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md): direct dependencies, official APIs/MCPs, and conceptual inspirations.
- [docs/VAGAS_ABUSIVAS.en.md](docs/VAGAS_ABUSIVAS.en.md): how to tell demanding, unbalanced, and possibly illegal job ads apart, with Brazilian law, scope and pay references, and a reading by level in cybersecurity.
- [docs/VAGAS_POR_AREA.en.md](docs/VAGAS_POR_AREA.en.md): what is fair to ask in each Tech and Design track, with market data, Tech pay ranges, and the laws that matter most in these areas.
- [docs/DECISOES.en.md](docs/DECISOES.en.md): why the project was built this way, with the problem, the choice, and the cost of each decision.
- [docs/SOURCES_NOTES.md](docs/SOURCES_NOTES.md): sanitized technical notes on sources, APIs, and verified limitations.
- [How I have been building VagaXcore](https://www.tabnews.com.br/Taresu/pitch-como-construi-o-vagaxcore-um-agregador-local-open-source-de-vagas-tech): TabNews article from December 2026 on the technical decisions behind the project (in Portuguese).
- [AGENTS.md](AGENTS.md): engineering guide for contributors and local agents.
- License: [AGPL-3.0](LICENSE), with rules for the [name and logo](TRADEMARK.md). Up to version 1.0.1, [MIT](LICENSES/MIT.txt).
