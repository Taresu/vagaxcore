# VagaScore — Local-First, ATS-Aware Job Scout

**Leia em Português:** [README.md](README.md)

**VagaScore** (*Vaga Score · Vagas Core*) is a **100% local-first** job aggregator and triage engine built primarily for the Brazilian market. The name carries a clear double reading: **Vaga Score** (transparent, evidence-based scoring of how well each *job fits the candidate*) and **Vagas Core** (the open-source core engine for job collection and triage)—running entirely on your own machine, IP address, and optional API keys, without uploading your resume to third-party servers.

- **100% local-first**: profile, applications, notes, feedback, and caches live strictly inside `data/` (gitignored).
- **No login and no auto-apply**: no logged-in LinkedIn `li_at` cookie scraper, no mass-apply bots, and no spam.
- **Transparent, ATS-aware triage**: explainable Fit (0–100) evaluating the **job for the candidate**—never a proprietary ATS simulator or punitive candidate score.
- **4 web screens at `http://127.0.0.1:7433`**: **Hoje**, **Vagas**, **Candidaturas** (Kanban), and **Mercado**.

> **Compatibility:** continuously tested on **Ubuntu 24.04** and **Windows 11** (no Docker required). Other Linux distributions (Debian, Fedora, Arch, Kali, Mint, etc.) and macOS are expected to work as well — they simply are not tested in CI yet (feedback is welcome).

---

## Get started (step-by-step guide)

**Prerequisites:** **`git`** (or the repository `.zip`) + **[`uv`](https://docs.astral.sh/uv/)** (recommended — downloads Python 3.12+ automatically if missing) **or** Python 3.12+ with `venv` and `pip`.

<details>
<summary><strong>Step 1 — Install <code>uv</code> (if not already installed)</strong></summary>

**Linux / macOS (Bash/Zsh):**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
# Alternatives: brew install uv (macOS/Linuxbrew) | pacman -S uv (Arch) | pipx install uv
```

> Open a new terminal or run `source ~/.local/bin/env` so `uv` is available on your `PATH`.

**Windows 11 (PowerShell):**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
# Alternative via winget:
# winget install --id=astral-sh.uv -e
```

> Reopen PowerShell after installing so your `PATH` refreshes.

</details>

<details>
<summary><strong>Step 2 — Clone and run on Linux / macOS (Bash/Zsh)</strong></summary>

*(Continuously tested on Ubuntu 24.04; other Linux distributions and macOS are not yet covered in CI.)*

```bash
git clone https://github.com/Taresu/vagascore.git
cd vagascore
uv sync

# Try onboarding with the bundled fictional CV (or pass your own .pdf, .txt, or .md resume):
uv run vcore init --pack tech-br --cv examples/tech-junior/sample_cv.md
uv run vcore doctor
uv run vcore run
uv run vcore serve
```

Open **`http://127.0.0.1:7433`** in your browser.

> During interactive setup (`vcore init`), press **Enter** to accept `[bracketed]` defaults or skip optional prompts.

</details>

<details>
<summary><strong>Step 2 — Clone and run on Windows 11 (PowerShell)</strong></summary>

```powershell
git clone https://github.com/Taresu/vagascore.git
cd vagascore
uv sync

# Try onboarding with the bundled fictional CV (or pass your own .pdf, .txt, or .md resume):
uv run vcore init --pack tech-br --cv examples\tech-junior\sample_cv.md
uv run vcore doctor
uv run vcore run
uv run vcore serve
```

Open **`http://127.0.0.1:7433`** in your browser.

> During interactive setup (`vcore init`), press **Enter** to accept `[bracketed]` defaults or skip optional prompts.

</details>

<details>
<summary><strong>Alternative without <code>uv</code> (Python 3.12+ with <code>venv</code> + <code>pip</code>)</strong></summary>

```bash
git clone https://github.com/Taresu/vagascore.git
cd vagascore
python3 -m venv .venv
source .venv/bin/activate   # on Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -e .
vcore init --pack tech-br --cv examples/tech-junior/sample_cv.md
vcore doctor && vcore run && vcore serve
```

</details>

<details>
<summary><strong>Step 3 — Internship mode, quick test run, optional extras, and daily scheduling</strong></summary>

- **Test internship mode** with the bundled fictional CV:
  ```bash
  uv run vcore init --pack tech-br --cv examples/tech-estagio/sample_cv.md
  ```
- **Quick test collection** (no extras required):
  ```bash
  uv run vcore run --sources gupy,solides,programathor,meuhome --no-open
  ```
- **Optional extras** (`python-jobspy` for Indeed/Glassdoor and `playwright` for JS rendering):
  ```bash
  uv sync --extra all
  uv run playwright install chromium
  ```
- **For contributors** (run `pytest` and `ruff`):
  ```bash
  uv sync --extra dev
  uv run ruff check src tests && uv run pytest -v
  ```
- **Native daily scheduling** (`systemd --user` on Linux distros with systemd / Windows Task Scheduler on Windows 11):
  ```bash
  uv run vcore schedule install --time 08:30
  uv run vcore schedule status
  ```
- **CLI aliases**: both `vagascore` and `vcore` work (`vcore init`, `vcore run`, `vcore serve`, `vcore doctor`, `vcore schedule`).

</details>

---

## Learn more

<details>
<summary><strong>Why VagaScore exists (ATS, ethical positioning, and Fit scope)</strong></summary>

Modern hiring relies heavily on **ATS** (*Applicant Tracking Systems*) such as Gupy, Sólides, Quickin, Workday, and Greenhouse. Companies use **mass automated screening** and AI-assisted filtering to process thousands of applications per role.

Fighting automation with spam—mass auto-apply bots and dishonest keyword stuffing—hurts everyone and puts candidate accounts at risk.

**VagaScore** takes the ethical, strategic path:

- **No auto-apply and no spam**: you decide every single role you apply to.
- **No mandatory login or cookies**: the logged-in LinkedIn `li_at` cookie scraper is intentionally excluded to avoid account restriction risks.
- **Transparent, ATS-aware triage**: the **Fit score (0–100)** explains exactly which requirements have evidence in your local profile, which gaps remain, what the work model is, and how verifiable the posting date is.
- **Honest scope**: VagaScore's Fit is **transparent local ATS-aware triage** evaluating the **job for the candidate**—it is **not** a simulator or guarantee of passing any proprietary ATS algorithm, and **not** a credit score or punitive ranking of candidates.
- **100% local-first**: all private files (`config.yml`, profile, applications, notes, feedback, caches) live strictly inside `data/` (gitignored).

</details>

<details>
<summary><strong>Full feature breakdown (sources, Junior/Internship modes, Tech BR pack, and 4 web screens)</strong></summary>

- **Public no-login sources**: Gupy portal API, Sólides official candidate MCP, Quickin sitemap + JSON-LD, LinkedIn public guest search, Catho, Indeed BR and Glassdoor (via optional `python-jobspy`), ProgramaThor, Trampos.co, and MeuHome.
- **Optional BYOK (`.env`)**: public LinkedIn hiring-post discovery (`linkedin_posts`) using your own Tavily, Serper, or Brave API key.
- **Parameterized seniority modes**:
  - **Graduated / Junior** (`examples/tech-junior/`): junior/trainee = 15/15, mid = 10/15, senior/specialist capped at 60, internships excluded.
  - **Internship** (`examples/tech-estagio/`): `only_internships: true`, inverted seniority curve (internship = 15/15, mid/senior capped), and Gupy `type_sweeps: [vacancy_type_internship]`.
- **Tech BR pack (`packs/tech-br.yml`)**: PT/EN synonyms across Backend, Frontend, Fullstack, Mobile, Cloud/DevOps, Data/AI, QA, and Security, non-tech exclusions (including physical/workplace safety roles), and Gupy/LinkedIn search shortcuts.
- **4 autonomous web screens** (PT-BR UI at `http://127.0.0.1:7433`): **Hoje**, **Vagas**, **Candidaturas** (Kanban + notes + deadlines + feedback + funnel calibration), and **Mercado**.
- **Native daily scheduling (`vcore schedule install`)**: `systemd --user` (`Persistent=true`) on Linux distributions with systemd and Windows Task Scheduler (`StartWhenAvailable=true`) on Windows 11.

</details>

<details>
<summary><strong>Optional AI-agent workflow (Claude Code, Codex, Antigravity)</strong></summary>

You can use `vagascore` completely standalone from the terminal and browser, **or** open your local clone with AI agents such as Claude Code, Codex, or Antigravity. [AGENTS.md](AGENTS.md) and [CLAUDE.md](CLAUDE.md) guide agents to refine truthful evidence inside `data/candidate_profile.yml` without ever committing `data/` or `.env`.

</details>

<details>
<summary><strong>Security & privacy (local hardening, XSS/SSRF guards, and optional Tailscale access)</strong></summary>

- Binds to **`127.0.0.1:7433`** by default (zero network exposure).
- Hardened response headers (`X-Robots-Tag: noindex`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `CSP: frame-ancestors 'self'`, `Cache-Control: no-store` on `/api/`).
- External job URLs are sanitized to `http://` and `https://` only (`safe_http_url`), blocking `javascript:` / `data:` links.
- SSRF protection on optional employer-page lookups (`--resolve-employer`) blocks `localhost`, `.local`, `.internal`, loopback, and private/link-local/reserved IP ranges.
- For optional private-network / Tailscale exposure (`100.64.0.0/10`), the server provides HMAC-signed cookies (`vcore serve --new-key`), rate limiting, and CSRF checks (`Origin` / `Sec-Fetch-Site`).
- Atomic UTF-8 file writes with short Windows retry and cross-platform `filelock` locking.

</details>

---

## Documentation & Credits

- [CHANGELOG.md](CHANGELOG.md) — release history and public roadmap (SemVer).
- [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md) — direct dependencies, official APIs/MCPs, and conceptual inspirations.
- [docs/SOURCES_NOTES.md](docs/SOURCES_NOTES.md) — sanitized technical notes on APIs, MCPs, and verified pitfalls.
- [AGENTS.md](AGENTS.md) — engineering guidelines and optional AI-agent workflow.
- License: [MIT](LICENSE).
