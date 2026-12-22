# Changelog

All notable changes to **VagaXcore** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.7.0] - 2026-12-22

### Adicionado

- A parte de requisitos do Fit agora separa o que é obrigatório do que é diferencial. O que o anúncio marca como "diferencial", "desejável" ou "nice to have" conta metade, e o Raio-X mostra à parte. O Mercado ordena o que estudar primeiro pelos requisitos e mostra em quantas vagas o termo é só um diferencial. O que não está claramente marcado conta como antes.

### Modificado

- Os READMEs explicam que o Fit segue regras fixas, sem IA, como a atualização confere o arquivo baixado e os avisos do Windows e do macOS na primeira abertura.
- Nomes de especialidades mais claros: "Motion, vídeo e 3D", "Blue Team / SOC", "Red Team / Pentest" e "Linux, servidores e banco de dados". A especialidade já salva continua funcionando.
- Os iniciadores abrem o navegador quando o servidor está pronto, na porta que ele realmente usa, e não mais depois de 2 segundos fixos.
- A coleta de Design ficou mais rápida: menos buscas repetidas e mais termos em cada busca no LinkedIn. Um `config.yml` salvo por uma versão anterior mantém `group_size: 3`; para ter a coleta mais curta, troque para `5` em `sources.linkedin_public`.

### Corrigido

- O tempo de existência da empresa ("há 20 anos no mercado") não prejudica mais uma vaga júnior, "PL/SQL" não é mais lido como "pleno", e um nível explícito no título vale mais que "consultor".
- As habilidades são comparadas por palavras inteiras: "scala" não é mais encontrada em "escalabilidade". "React e React Native" conta as duas.
- "Desenvolvedor III" conta como sênior, e "Analista de Gerência de Redes" não é mais tratado como cargo de gestão.
- Uma vaga que ficou sem detalhes por falha de rede é tentada de novo depois de 6 horas, e não de 7 dias, e uma coleta interrompida guarda os detalhes já lidos.
- Recalcular as notas mantém o estado das fontes da última coleta.
- O texto entre "<" e ">" que não é uma tag, como em "< 2 anos ou > 1 projeto", volta a aparecer.
- A área de Segurança encontra "Cyber Segurança", "Segurança Ofensiva", "Redes e Segurança" e cargos de vulnerabilidades, e não confunde mais segurança do trabalho, alimentar, patrimonial ou viária com segurança da informação.
- A área de Design encontra plurais como "Editor de Vídeos" e não confunde mais design mecânico, eletrônico ou de interiores com UX/UI. "Design Engineer" só conta quando o anúncio também cita um termo de design digital.
- Em QA, títulos que dizem só "QA" ou "Analista de Testes" contam para "Testes manuais e funcionais", antes chamada "Geral", e também para "Automação" quando a descrição pede automação de testes. "Analista de Testes Automatizados" conta só para "Automação".
- Vagas de administração de banco de dados (DBA) são encontradas em Infra e cloud, e as de TOTVS, Protheus e ADVPL em "SAP e ERP".
- O exemplo do site também mostra "Pesquisa UX", e um teste compara o site com os pacotes.
- Salvar a tela Configurar mantém o que foi escrito à mão no `config.yml`, como `check_updates: false`, `max_days` e os limites das fontes.
- Uma coleta e uma atualização não começam mais ao mesmo tempo, e as notas não são recalculadas no meio de uma coleta.
- Na instalação como pacote Python, a atualização volta para a versão anterior quando a nova falha. A mesma versão ou uma mais antiga nunca é instalada.
- Quando uma atualização falha e as dependências também não podem ser restauradas, a mensagem diz que os arquivos voltaram e o que fazer.
- O `iniciar-windows.bat` mostra erro para qualquer código de falha, funciona em pastas de rede e avisa quando falta o arquivo da atualização.
- Mais de 300 habilidades são recusadas com uma mensagem, em vez de cortadas em 100 sem aviso.
- Pedidos com JSON inesperado recebem uma resposta clara, e não um erro do servidor.
- A espera depois de um bloqueio do LinkedIn não passa mais do limite de tempo da fonte.

### Segurança

- Instruções dirigidas a ferramentas de IA também são encontradas quando estão divididas por tags, escritas como entidades HTML ou sem acentos. Mais formas de esconder texto são reconhecidas, e a empresa e o local da vaga também são limpos.
- Os anúncios são limpos antes de juntar os duplicados, para que um texto escondido não faça uma cópia ser a escolhida.
- Ler a modalidade e o HTML escondido de um anúncio não fica mais muito lento em textos cheios de links ou tags incompletos.
- O servidor local recusa alterações pedidas por outros sites da mesma máquina e bloqueia objetos incorporados e a troca do endereço base da página.

## [0.6.2] - 2026-12-21

### Added

- Expanded `packs/tech-br.yml` with Pesquisa Código Fonte 2026 Brazilian stacks and AI coding assistants: `ADVPL`/`TOTVS Protheus`, `Salesforce`/`Apex`/`Lightning`/`LWC`, `Clojure`, `CodeIgniter`, `VB.NET`, `Automation Anywhere`, `Blue Prism`, `Claude Code`, `GitHub Copilot`, `Cursor`, `Codex CLI`, `Microsoft Copilot`, `Gemini Code Assist`, `Amazon Q Developer`, and `Devin`, with `skill_families` and `ambiguous_terms` guards (`apex`, `lwc`, `cursor`, `copilot`).
- Added optional `origin` and `referred_by` ("Origem / Indicação") tracking to `ApplicationStore`, `POST /api/jobs/manual`, the external job modal on `Vagas`, and the Kanban cards and summary on `Candidaturas`.

### Changed

- The example on the website also shows the share of requirements met, next to the count.
- Initial setup now separates the search area from the specialty the person is most interested in, which expresses interest and not mastery. Collection covers the entire selected area; sibling specialties remain in the results with 10 rather than 20 area points. The web setup and CLI support these preferences while legacy multi-track configs retain their behavior. Area selection never assigns candidate skills. The title decides the area; a description only counts with two distinct area terms and never overrides a title from another area.
- Added the published Köchling & Wehner (2020) review and Wilson et al. (FAccT 2026) reanalysis to the website, both READMEs and both ATS guides after full-text verification, with page references and limitations. The 2026 paper reuses the 2025 sample; its viewing-time comparison is confounded by task order.

### Fixed

- "Diretor(a) de Arte" is no longer discarded as a management role.
- Menu links on the website stop right below the menu; the offset for the fixed menu was applied twice.
- Specialty buttons on the website keep their height when an area has a single row of them, as QA does.

## [0.6.1] - 2026-12-21

### Changed

- The website, the `README` and `docs/ATS` cite only peer-reviewed studies that were read in full. Company surveys, preprints and working papers moved to a separate table in `docs/ATS`, labeled as such.
- The website keeps the focused element out from under the fixed menu, follows the reader's default font size, and links the example terms to a published count (`docs/TERMOS_DO_SITE.md`).

### Fixed

- **Configurar** opens again on Windows in Portuguese with Python 3.15. The answer from the Windows Task Scheduler has accents in an older encoding, which made the page fail with an error 500.

## [0.6.0] - 2026-12-21

### Added

- **Excluir** button for external jobs on `Vagas` (`DELETE /api/jobs/manual/<id>`). It asks for confirmation and lets the user choose whether the job also leaves `Candidaturas`.

### Changed

- The website shows each screen in tabs that change by themselves, with pause, arrows, keyboard and swipe, in light and dark themes, and has sections on AI in hiring and on AI agents that interview, with their sources and limits. A new page, `/fit/`, explains every rule of the Fit score with an example and its limits. The headline goes through its verbs once and stops, so the pause button is gone.
- The X-ray example on the website is interactive: visitors choose an area and a specialty, mark what they know and see how many requirements they meet and how the score adds up, with the same math as the program. The menu stays on screen, and each section opens with what matters in view. Phones get their own, lighter screenshots and can swipe between screens.
- New screenshots, in Portuguese and with the current screens.

### Fixed

- `README` and `docs/ATS` had wrong figures for the 2026 meta-analysis (it covers 53 studies and 24,578 participants) and gender results that the authors of the 2024 bias audit later reported as inverted. An adoption figure that could not be checked was replaced by the Harvard survey.
- Saving an external job again with a corrected description updates the list even after a collection.

## [0.5.0] - 2026-12-21

### Added

- Local `.docx` (Word) resume extraction (pure stdlib `zipfile` + XML parser with size limit and `<!DOCTYPE`/`<!ENTITY` rejection) and a deterministic local readability checklist (`audit_cv_readability()` / `inspect_cv_file()`) displayed inside `/configurar` after upload.
- External job analyzer and saver (`+ Analisar vaga avulsa`): `POST /api/jobs/analyze`, `POST /api/jobs/manual`, `pipeline.evaluate_single_job()`, and persistent `data/manual_jobs.json` protected from filter drops across `--rerender` runs, with modal UI on `Vagas` and quick shortcut on `Hoje`.
- Practical ATS formatting checklist (Canva, Word, multi-column PDFs, and Gupy form fields) in `docs/ATS.md` and `docs/ATS.en.md`.

### Changed

- The README shows the logo, and its mind map gives each branch a distinct color, readable in light and dark themes.
- The website now explains how the score works and is the starting point for installing. Its title rotates through what the program does, with a pause button. The README focuses on the terminal, development, and technical details.

## [0.4.0] - 2026-12-21

### Added

- Double-click launcher for macOS (`iniciar-mac.command`) and scheduled collections on macOS (launchd), in `vxcore schedule` and on `/configurar`.
- `iniciar-windows.bat` finishes an update and opens VagaXcore again in the same window.
- Releases now include `vagaxcore.zip`, the Python package and `SHA256SUMS.txt`, built when a version tag is pushed.
- Download and installation page with steps for each system: https://vagaxcore.thales-salata.dev/
- **Update from the program itself:** an "Atualizar agora" button on `Hoje` and `/configurar`, and the `vxcore update` command (`--check` only checks, `--yes` skips the question). It works for `.zip`, Git and Python package installs: downloads come only from GitHub Releases and must match the published SHA-256, the files in `data/` are copied to `data/backups` first, and the previous version returns if the new one does not start. Docker shows the right command to run on the computer.
- Section **6. Atualizações** on `/configurar`, with the installed version and "Verificar agora", and a small badge on the other pages.
- Desktop notification of a new version after a scheduled collection, once per version, on Linux, Windows and macOS.
- `scripts/build_release.py` builds the files attached to a release.
- Expanded `packs/tech-br.yml` to 500+ skills (550+ with certifications) covering AWS, Microsoft Azure, GCP, and Oracle/OCI services, AI/AI Agents/MCP/RAG/vector DBs, Microsoft Office/Excel/Power Platform, backend/frontend/mobile/data frameworks and docs, `ambiguous_terms` disambiguation, Tech/Cybersecurity `scope_alerts` (`it_general_support`, `tech_sales_marketing`, `tech_admin_drift`), and neutral `info_signals` (`oncall_shift`, `technical_test`, `travel_cnh`).
- Pack-driven scope-creep alerts (`scope_alerts`), neutral informational badges (`info_signals`, including `Pede portfólio`), and track-scoped gap evaluation in `pipeline.py`, `Hoje`, and `Vagas` (with Raio-X details) so out-of-scope requirements (copywriting, scripts, video editing, Google Analytics, social media metrics, portfolio) flag attention points without penalizing a candidate's Fit score.
- Design domain pack (`packs/design-br.yml`) and fictional persona (`examples/design-ux-ui/`) covering UX/UI & Product Design, Graphic & Visual Design, Branding, Motion/3D, Social Media, and UX Research, with Brazilian false-positive exclusions and pack-agnostic onboarding in `wizard.py` and `/configurar`.
- Desktop-only one-click local collection endpoints (`POST /api/run`, `GET /api/run/status`) and **"Buscar vagas agora"** buttons on `Hoje` and `/configurar`.
- Beginner-friendly `.zip` launcher scripts (`iniciar-windows.bat` and `iniciar-mac-linux.sh`) plus `.zip` onboarding guides in `README.md` and `README.en.md`.
- Non-intrusive release update checker (`core/update_check.py`) with 24-hour local cache (`data/cache/update_check.json`), opt-out (`check_updates: false` or `VAGAXCORE_NO_UPDATE_CHECK=1`), Web UI banners on `Hoje` and `/configurar` (`GET /api/update-check`), CLI notices in `doctor`/`run`/`serve`, and update guides in `README.md` / `README.en.md`.
- Flexible-frequency cross-platform scheduling (`daily`, `weekdays`, `every_12h`, `every_6h`, `weekly` with `--weekday mon..sun`) for Linux `systemd --user` and Windows Task Scheduler in both CLI (`vxcore schedule install`) and the desktop-only section **5. Agendamento automático** on `/configurar` (`/api/schedule`, with Docker host-command guidance).
- Official SVG tab icons (`docs/icons/*.svg`), a Mermaid system mind map, and a documented project file-structure/architecture tree in `README.md` and `README.en.md`.
- Domain packs accept `skill_families` (umbrella skill to specific tools) and `related_terms` (same area, used only for relevance), documented in `docs/SCHEMAS.md`.
- The `tech-br` pack recognizes over 340 skills, adding security tools, practices and frameworks (NIST, CIS Controls, EDR, WAF, Entra ID, Zscaler, Fortinet, log analysis, playbooks, detection engineering, least privilege, encryption), infrastructure (Ansible, PowerShell, HashiCorp Vault, OpenVPN), backend and data (NestJS, Flask, Kafka, RabbitMQ, Databricks) and applied AI (LLM, RAG, MCP, LangChain, AI agents).
- Domain packs accept `ambiguous_terms` for names that are also common words, such as `Make` and `Go`, and `ignored_phrases` for expressions such as `go-live`.
- Domain packs accept `certifications` (CISSP, CompTIA Security+, SC-200, OSCP and others). A certification in the profile counts as evidence, and a missing one is never a gap.

### Changed

- The short command is now `vxcore`. `vcore` keeps working.
- README (PT and EN): a short mind map at the top, a numbered getting-started guide for people who do not code, and collapsible long sections and FAQ.
- One update notice per moment: the banner appears only on `Hoje`, `vxcore run` repeats it at most once a day and `vxcore serve` leaves it to the page.
- Fit now lists a tool requested by the job as a gap unless the profile names that tool, so scores can be lower than in 0.3.2 for the same profile. Re-import the resume or review the skills in **Configurar** to refresh profiles created earlier.

### Fixed

- The server waits for valid code before reloading, so saving or merging files no longer stops it.
- The `design-br` pack records the tool written in the resume (`Hotjar`, `HTML`, `CSS`, `Wireframe`, `Blender`) instead of the first name of a related group, and `AI` no longer means Illustrator.
- A collection started from the browser prints the failure reason in the terminal.
- Resume import records the skills written in the resume (`Pytest` stays `pytest`, `PostgreSQL` stays `postgresql`) instead of the first name of a related group.
- Gaps only list terms that appear in the job posting, including when it uses another name for the skill (`Mongo` for `mongodb`).
- Overlapping names are told apart: `React Native` no longer counts as `react`, `Anthropic API` as `rest api`, `Azure AD` as `azure` or `SOC 2` as `soc`.
- Common spellings are recognized as the same skill, such as `ISO/IEC 27001`, `PCI DSS`, `OAuth 2.0` and `IPS/IDS`.
- `hoje.html`, `vagas.html` and `mercado.html` in `data/output/` open directly from disk with styles, scripts and working links between pages.

## [0.3.2] - 2026-12-21

### Security

- Enforced strict default `Host`-header validation (`localhost`, `127.0.0.1`, `::1`) in `web/server.py` to prevent DNS rebinding against local instances. Private LAN IP `Host` headers are accepted only when explicitly bound to LAN (`allow_lan_ips` / `allow_lan`), and custom remote hosts (such as Tailscale Serve) require `server.allowed_hosts`.

### Changed

- Replaced the **Configurar** tab text with an accessible gear icon, switched the theme button to a sun/moon SVG icon toggle, and aligned the desktop topbar onto a single row across all 5 documentation screenshots (PR #23).
- Overhauled `README.md` and `README.en.md` for SEO, GEO, and AEO while preserving the centered ASCII art banner (PR #22).
- Updated `SECURITY.md` supported versions to `0.3.x`.

### Fixed

- Persisted the pre-filter, pre-override deduplicated snapshot to `output/raw_jobs.json` so `--rerender` and filter changes in `/configurar` (such as toggling `Remoto` back to `Tanto faz`) restore previously filtered jobs without requiring a fresh scrape.
- Applied manual modality overrides from `data/job_modalities.json` inside `pipeline.run_pipeline()` before filtering and after detail enrichment so user corrections take effect on `--rerender`.
- Validated `tracks`, `preferred_modalities`, and `preferred_contracts` against pack definitions and ran `assemble_config()` + `validate_config()` before writing `config.yml` and `candidate_profile.yml` in `/api/setup` and `wizard.run_init()`.
- Bundled `packs/` into `vagaxcore/packs` via Hatchling `force-include` in `pyproject.toml` so built wheels include `packs/tech-br.yml`.

## [0.3.1] - 2026-12-21

### Changed

- Removed repetitive `Vaga Score + Vagas Core` and `Raio-X` phrasing from the README and CLI ASCII banner subtitle (PR #20).
- Refreshed all Web UI screenshots (`docs/screenshots/*.png`) to display the 5 navigation tabs and added `docs/screenshots/configurar.png` showcasing `/configurar`.

### Fixed

- Prioritized explicit `fullstack` / `full-stack` / `full stack` job titles in `pipeline._classify_track()` so fullstack postings mentioning multiple backend/frontend tools are classified as `fullstack` instead of `backend`.

## [0.3.0] - 2026-12-21

### Added

- Local Web Setup & Preferences screen (`/configurar`, `POST /api/setup`, `POST /api/setup/parse-cv`) with automatic first-run redirect from `/` when `data/config.yml` is missing, local `.pdf`/`.txt`/`.md` CV parsing, and ongoing browser editing of profile, cities, tracks, skills, exclusions, and sources (PR #14).
- Flexible job preferences in Web Setup (`/configurar`), CLI onboarding (`vcore init`), `pipeline.filter_jobs()`, and `scoring/fit_engine.py`: multi-select seniority levels (`Estágio`, `Trainee`, `Júnior`, `Pleno`, `Sênior`, including dedicated `senior` Fit mode), work model preferences (`Remoto`, `Híbrido`, `Presencial`, or `Tanto faz`), and contract type preferences (`Estágio`, `Trainee`, `CLT`, `PJ`, or `Tanto faz`) (PR #17).
- Dedicated Information Security / Cybersecurity search tiers (`security` and `security_internship` in `packs/tech-br.yml`), expanded PT/EN synonyms and exclusions for non-IT physical/occupational safety roles, automatic security-focused query routing in `wizard.py` and `query_catalog.py`, and a complete fictional cybersecurity persona (`examples/tech-seguranca/`) (PR #16).
- Plain-language ATS (*Applicant Tracking System*) definition, verified studies, meta-analyses, and real-world Brazilian/global ATS platform guides in `docs/ATS.md`, `docs/ATS.en.md`, `README.md`, and `README.en.md` (PR #15).
- Step-by-step mobile access guide (`Acessar pelo celular (Wi-Fi local ou Tailscale)` / `Access from your phone (local Wi-Fi or Tailscale)`) in `README.md` and `README.en.md` (PR #18).
- Versioned public schemas (`schema_version: 1` for `config.yml`, `jobs.json`, and `search_status.json` in `core/schemas.py`, documented in `docs/SCHEMAS.md`) (PR #13).
- Plugin discovery via Python `importlib.metadata.entry_points` (`vagaxcore.sources`, `vagaxcore.packs`, `vagaxcore.pipeline_hooks`, `vagaxcore.web_extensions` in `core/plugins.py`) (PR #13).
- Pipeline extension hooks (`post_dedup`, `post_filter`, `post_score` via `register_pipeline_hook()` or `run_pipeline(..., hooks=...)`) and Web UI extension hooks (`create_app(..., extra_blueprints=..., extra_tabs=...)`) without forking core modules, plus README customization and fork tip (PR #13).
- Multi-city posting grouping (`pipeline.group_multicity`) collapsing duplicate company + title + modality listings across different cities onto the highest-Fit card while preserving tracked applications and showing `+N cidade(s)` badges in `Hoje` and `Vagas` (PR #12).
- Client-side sorting selector (`Ordenar por`: `Maior Fit`, `Prioridade de ação`, `Mais recentes`, `Prazo mais próximo`) powered by `job_priority.js` on the `Vagas` screen (PR #12).
- Automatic cached `fetch_detail()` enrichment pass (`pipeline.enrich_details`) for Gupy, Sólides, and Catho using domain-allowlisted URLs and persistent `data/cache/job_details_cache.json` (PR #11).
- Prompt-injection and hidden-text sanitization (`core/posting_guard.py`) stripping hidden HTML via DOM parsing, invisible/obfuscation Unicode characters, and explicit LLM injection directives before scoring and rendering (PR #11).

### Fixed

- Made `query_catalog.ecosystem_gaps()` synonym-aware so canonicalized CV skills do not trigger false gaps against pack synonyms (PR #16).

## [0.2.1] - 2026-12-20

### Added

- Optional hardened Docker support (`Dockerfile`, `docker-compose.yml`, `.dockerignore`) running as non-root with `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges`, and localhost-only `127.0.0.1:7433` binding, plus automated Ubuntu CI Docker smoke testing (PR #7).

### Changed

- Migrated GitHub Actions workflow to Node.js 24 runtimes (`actions/checkout@v7`, `astral-sh/setup-uv@v10.4.2`, `gitleaks/gitleaks-action@v3`) with explicit least-privilege `permissions: contents: read` (PR #9).

### Fixed

- Resolved all 5 GitHub CodeQL Code Scanning alerts: replaced HTML comment regex filtering in `sources/linkedin_public.py` with BeautifulSoup `Comment` DOM parsing, returned a static 400 validation error in `web/server.py` instead of exposing exception messages, and declared explicit `contents: read` token permissions in `.github/workflows/ci.yml` (PR #9).
- Decode HTML entities before shortening job summaries so non-breaking spaces from real listings do not appear literally or cause horizontal overflow on mobile (PR #8).
- Reject unreadable, empty, or unrecognized CV imports before replacing existing candidate data; scanned PDFs now explain the lack of built-in OCR instead of receiving default skills (PR #8).

## [0.2.0] - 2026-12-20

### Added

- Open-source community health files (`CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `.github/ISSUE_TEMPLATE/`, `.github/PULL_REQUEST_TEMPLATE.md`), `[project.urls]` metadata, and README CI/MIT/Python badges (PR #6).
- Conceptual and visual identity guide in `docs/DESIGN.md` covering the VagaXcore brand mark, color system, iconography, and tone guidelines.
- Unicode block ASCII art banner for `VagaXcore` (8-row, 80-column centered banner with taller `X`) printed by `vcore doctor` and featured in `README.md` / `README.en.md`.
- Four sanitized `1280x820` Web UI screenshots (`docs/screenshots/`) generated from 100% fictional demo data across light and dark themes.
- Original MIT geometric Chromosome + Core SVG brand mark, standalone `favicon.svg`, inline stroke SVG navigation icons (replacing emojis), and persistent light/dark theme toggle (`theme.js`).
- Fictional Markdown sample CVs (`examples/tech-junior/sample_cv.md` and `examples/tech-estagio/sample_cv.md`) for testing `vcore init --cv` out of the box.

### Changed

- Aligned `requires-python = ">=3.12"` and Ruff `target-version = "py312"`, removing vulnerable transitive `soupsieve 2.10` from `uv.lock` so only patched `soupsieve 4.1.6` is locked (resolving Dependabot alerts #1, #2, and #3).
- Synced Sólides MCP `clientInfo.version` automatically from `vagaxcore.__version__`.
- Enabled safe Jinja template auto-reload (`TEMPLATES_AUTO_RELOAD`) and full package `.py` reload watching in `vcore serve` (respecting `--no-reload` while keeping Flask `debug=False`).
- Adopted the geometric Chromosome + Core SVG emblem (`_brand.html.j2` and `favicon.svg`) and renamed the Fit breakdown modal/trigger copy to **Raio-X do Fit**.
- Rebranded project, Python package, CLI entrypoint, and GitHub repository from VagaScore (`vagascore`) to VagaXcore (`vagaxcore`), keeping the short `vcore` CLI alias.
- Sharpened README positioning around separating signal from noise in the AI-agent era and documented `uv` / `venv` setup with official links.
- Replaced the placeholder yellow accent palette in `styles.css` with a calm deep-slate and deep-teal palette (`#0e151b` / `#14b8a6` dark, `#f6f8f9` / `#0f766e` light) reserving green strictly for high Fit / covered skills.

### Fixed

- Enforced `Sec-Fetch-Site: cross-site` and mismatched `Origin` CSRF checks on all local mutations, added fail-closed DNS public-IP resolution checks and manual redirect validation (max 3 hops) in `sources/employer_page.py`, and expanded `BOARD_HOSTS` (PR #4).
- Used word-boundary matching in `_classify_track`, prioritized `fullstack`, refined `backend`/`data_ai` signals in `packs/tech-br.yml`, rewrote `_format_description` as a single regex pass over escaped text, and truncated card summaries cleanly on word boundaries with ellipsis (PR #2).
- Skip sources whose optional dependency is not installed (`python-jobspy`) with status `skipped` instead of throwing `RuntimeError` or raising false `unavailable` alerts, and auto-detect `jobspy` during `vcore init`.
- Clear stale source cache files (`data/cache/*.json`, preserving `employer_modality.json` and user files) when re-running `vcore init`.
- Normalize remote locations in cross-source deduplication so remote postings with `location="Remoto"` and `location=""` merge and retain verified `publication_evidence`.
- Demote `Banco de talentos` (`talent_pool`) listings below open roles during sorting and display a `Banco de talentos` badge in `Hoje` and `Vagas`.
- Display `[Enter para pular]` explicitly on optional `vcore init` prompts with an onboarding tip, and normalize PT/EN track aliases (e.g., `segurança`, `appsec`, `dados`, `devops`).
- Split InfoSec synonym groups (`appsec`, `devsecops`, `pentest`, `soc`, `siem`, `owasp`, `iam`, `cloud security`, `grc`, `resposta a incidentes`, `gestão de vulnerabilidades`) and exclude non-IT workplace/physical safety titles (`segurança do trabalho`, `segurança patrimonial`, `tst`) in `packs/tech-br.yml`.
- Sanitize job URLs to `http://` / `https://` only (`safe_http_url` in `pipeline.py`, `server.py`, and `candidaturas.html.j2`) and block loopback, private, link-local, multicast, reserved, and `.local`/`.internal` hosts in `sources/employer_page.py`.
- Normalize parenthetical and feminine PT-BR role titles (`Desenvolvedora`, `Desenvolvedor(a)`, `Engenheira`, `Programadora`) in `scoring/scorer.py`, `scoring/fit_engine.py`, and `packs/tech-br.yml` so gendered titles score full area points for all candidates.
- Populate track-specific internship `target_roles` for all 8 Tech tracks (including `security`, `cloud_devops`, and `data_ai`) in `onboarding/wizard.py`.
- Prefix `vcore init` next-step hints and `vcore doctor` missing-config guidance with `uv run`.
- Check `.lock` file existence while the `filelock` context is held in `tests/test_storage_and_lock.py` so the test passes on `windows-latest` (`WindowsFileLock` unlinks the file on release).

## [0.1.0] - 2026-12-20

### Added

- Cross-platform core (`Ubuntu 24.04` and `Windows 11`) powered by `uv`, `filelock`, atomic UTF-8 persistence with short Windows retry, pure-Python server respawn, and native daily scheduling (`systemd --user` / Windows Task Scheduler).
- Eleven no-login / BYOK source adapters (`gupy`, `solides`, `quickin`, `indeed`, `glassdoor`, `catho`, `linkedin_public`, `programathor`, `trampos`, `meuhome`, and optional `.env`-backed `linkedin_posts`) plus manual `register_source()` plugin hook.
- Evidence-based work-model resolution (`sources/modality.py`), fail-closed employer-page verification (`sources/employer_page.py`), conservative publication freshness tracking (`core/freshness.py`), and per-source coverage/health reporting (`core/source_health.py`).
- Transparent, deterministic, level-parameterized Fit engine (`scoring/fit_engine.py`) with `junior`, `internship` (inverted curve), and `mid` modes, 4 explainable dimensions summing to 100 (Requirements /45, Area /20, Location /20, Seniority /15), and opt-in affirmative badges without inflating Fit scores.
- Curated PT/EN `packs/tech-br.yml` domain pack and fictional reference examples (`examples/tech-junior/` and `examples/tech-estagio/`).
- Hybrid CLI onboarding (`vcore init`), environment diagnostics (`vcore doctor`), pipeline runner (`vcore run`), and local-first server (`vcore serve`).
- Hardened Flask server (`127.0.0.1:7433` default, optional HMAC cookie, rate limiting, CSRF checks, security headers, gzip, Tailscale/internal-only support) and 4 autonomous PT-BR screens (`Hoje`, `Vagas`, `Candidaturas` Kanban + empirical funnel calibration, `Mercado`).
- GitHub Actions CI matrix (`ubuntu-24.04` and `windows-latest`) with linting, Bandit security rules, unit tests, CLI smoke checks, anti-leak hygiene checks, Gitleaks secret scanning, and `pip-audit`.

### Fixed

- Removed overly broad bare internship terms (`"estágio"`, `"intern"`) from `examples/tech-estagio/config.yml` and `onboarding/wizard.py` `INTERNSHIP_ROLES` so non-Tech commercial internships are not matched as Tech roles; added regression coverage.
