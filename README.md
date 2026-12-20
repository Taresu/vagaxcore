# VagaScore — Local-First, ATS-Aware Job Scout

**Read this in English:** [README.en.md](README.en.md)

**VagaScore** (*Vaga Score · Vagas Core*) é um agregador e triador de vagas **100% local-first**. O nome carrega duas leituras diretas: **Vaga Score** (pontuação transparente que avalia a compatibilidade da *vaga para o candidato*) e **Vagas Core** (motor open-source de coleta e triagem que roda na sua própria máquina, no seu próprio IP e sem enviar seu currículo para servidores de terceiros).

---

## Por que o VagaScore existe?

Hoje, praticamente toda candidatura em escala passa por um **ATS** (*Applicant Tracking System*), como Gupy, Sólides, Quickin, Workday ou Greenhouse. Do lado das empresas, esses sistemas usam **triagem automatizada em massa** e filtros de palavras-chave / IA para lidar com milhares de currículos por vaga.

A resposta errada é combater automação com spam: bots de *auto-apply* em massa e preenchimento desonesto de palavras-chave (*keyword stuffing*) saturam processos seletivos, geram ruído para recrutadores e aumentam o risco de bloqueio das suas contas.

O **VagaScore** existe para o caminho ético e estratégico:

- **Sem auto-apply em massa e sem spam**: você escolhe cada vaga em que decide se candidatar.
- **Zero login/cookie obrigatório**: não incluímos scraper logado do LinkedIn (`li_at`), evitando risco à sua conta.
- **Triagem transparente *ATS-aware***: o **Fit (0–100)** mostra exatamente quais requisitos têm evidência no seu currículo local, quais são lacunas reais, qual é a modalidade e quão verificável é a data de publicação.
- **Honestidade técnica**: o Fit do VagaScore é uma **triagem local transparente *ATS-aware*** que avalia a **vaga para o candidato** — ele **não** é simulador nem garantia de aprovação em algoritmos fechados de ATS, e **não** é score de crédito ou ranqueamento punitivo de candidatos.
- **100% local-first**: todos os seus dados privados (`config.yml`, perfil, candidaturas, notas, feedbacks e caches) ficam exclusivamente na pasta `data/` (no `.gitignore`).

---

## Recursos principais

- **Cross-platform nativo**: testado continuamente no **Ubuntu 24.04** e **Windows 11** (sem exigir Docker). Outras distribuições Linux (Debian, Fedora, Arch, Kali, Mint, etc.) e macOS também tendem a funcionar normalmente — apenas ainda não foram testadas no CI (relatos são bem-vindos).
- **Fontes públicas integradas** (sem login): API Gupy, MCP oficial da Sólides, Quickin (sitemap + JSON-LD), LinkedIn público (guest), Catho, Indeed BR e Glassdoor (extra opcional `python-jobspy`), ProgramaThor, Trampos.co e MeuHome.
- **BYOK opcional** (`.env`): descoberta de posts públicos de contratação no LinkedIn (`linkedin_posts`) usando **sua própria chave** Tavily, Serper ou Brave.
- **Dois modos de senioridade prontos** (parametrizáveis):
  - **Formado / Júnior** (`examples/tech-junior/`): júnior/trainee = 15/15, pleno = 10/15, sênior/especialista limitados a 60, estágios excluídos.
  - **Estágio** (`examples/tech-estagio/`): `only_internships: true`, curva invertida com estágio = 15/15, pleno/sênior limitados e varredura Gupy `type_sweeps: [vacancy_type_internship]`.
- **Pack Tech Brasil (`packs/tech-br.yml`)**: sinônimos PT/EN para Backend, Frontend, Fullstack, Mobile, Cloud/DevOps, Dados/IA, QA e Segurança, além de exclusões não-Tech e atalhos rápidos Gupy/LinkedIn.
- **4 telas web autônomas** (em `http://127.0.0.1:7433`):
  1. **Hoje**: prioridades do dia, alertas de saúde das fontes e atalhos rápidos.
  2. **Vagas**: filtros por texto, fonte, trilha, modalidade, faixa de Fit e estágio, com modal **? Diagnóstico**.
  3. **Candidaturas**: Kanban local (`Salvas`, `Prioridade`, `Candidatada`, `Entrevista`, `Proposta`, `Recusada`, `Arquivada`), notas, prazos, feedback e calibração empírica do funil.
  4. **Mercado**: "O que estudar" (gaps mais pedidos), trilhas Tech, modalidade, faixas de Fit, saúde/cobertura das fontes e descartes.
- **Agendamento nativo (`vcore schedule install`)**: `systemd --user` (`Persistent=true`) em distribuições Linux com systemd e Windows Task Scheduler (`StartWhenAvailable=true`) no Windows 11.

---

## Instalação rápida

### Pré-requisitos

- **`git`** para clonar o repositório (ou baixe o `.zip` direto pelo GitHub).
- **[`uv`](https://docs.astral.sh/uv/)** (recomendado — baixa o Python 3.12+ automaticamente se você não tiver) **ou** Python 3.12+ com `venv` e `pip`.

### Passo 1 — Instalar o `uv` (se ainda não tiver)

**Linux / macOS (Bash/Zsh):**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
# Alternativas: brew install uv (macOS/Linuxbrew) | pacman -S uv (Arch) | pipx install uv
```

> Depois abra um novo terminal ou execute `source ~/.local/bin/env` para o comando `uv` ficar disponível no `PATH`.

**Windows 11 (PowerShell):**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
# Alternativa via winget:
# winget install --id=astral-sh.uv -e
```

> Reabra o PowerShell após a instalação para atualizar o `PATH`.

### Passo 2 — Clonar e rodar

#### Linux / macOS (Bash/Zsh)

*(Testado continuamente no Ubuntu 24.04; outras distros Linux e macOS ainda não foram validadas no CI.)*

```bash
git clone https://github.com/Taresu/vagascore.git
cd vagascore
uv sync
# Para quem for rodar testes/lint (contribuidores): uv sync --extra dev
# Opcional: Indeed/Glassdoor via JobSpy e render JS via Playwright
# uv sync --extra all
# uv run playwright install chromium

uv run vcore init --pack tech-br --cv examples/tech-junior/sample_cv.md
# (ou passe o caminho do seu próprio CV em .pdf, .txt ou .md)
uv run vcore doctor
uv run vcore run
uv run vcore serve
```

#### Windows 11 (PowerShell)

```powershell
git clone https://github.com/Taresu/vagascore.git
cd vagascore
uv sync
# Para quem for rodar testes/lint (contribuidores): uv sync --extra dev
# Opcional: Indeed/Glassdoor via JobSpy e render JS via Playwright
# uv sync --extra all
# uv run playwright install chromium

uv run vcore init --pack tech-br --cv examples\tech-junior\sample_cv.md
# (ou passe o caminho do seu próprio CV em .pdf, .txt ou .md)
uv run vcore doctor
uv run vcore run
uv run vcore serve
```

### Alternativa sem `uv` (Python 3.12+ com `venv` + `pip`)

```bash
git clone https://github.com/Taresu/vagascore.git
cd vagascore
python3 -m venv .venv
source .venv/bin/activate   # no Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -e .
vcore init --pack tech-br --cv examples/tech-junior/sample_cv.md
vcore doctor && vcore run && vcore serve
```

> Atalho CLI: tanto `vagascore` quanto `vcore` funcionam (`vcore init`, `vcore run`, `vcore serve`, `vcore doctor`, `vcore schedule install`).
>
> Quer testar no modo estágio antes de usar o seu próprio currículo?
> ```bash
> uv run vcore init --pack tech-br --cv examples/tech-estagio/sample_cv.md
> ```

---

## Uso opcional com agentes de IA

Você pode usar `vagascore` de forma 100% autônoma pelo terminal e navegador, **ou** abrir seu clone local com agentes como Claude Code, Codex ou Antigravity. Os arquivos [AGENTS.md](AGENTS.md) e [CLAUDE.md](CLAUDE.md) orientam o agente a refinar evidências em `data/candidate_profile.yml`, revisar vagas com honestidade e nunca expor `data/` ou `.env`.

---

## Segurança e privacidade

- Servidor local em **`127.0.0.1:7433`** por padrão (zero exposição na rede).
- Cabeçalhos endurecidos (`X-Robots-Tag: noindex`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `CSP: frame-ancestors 'self'`, `Cache-Control: no-store` em `/api/`).
- Se você expuser opcionalmente na sua rede/Tailscale (`100.64.0.0/10`), o servidor oferece cookie assinado via HMAC (`vcore serve --new-key`), limite de tentativas e proteção CSRF (`Origin` / `Sec-Fetch-Site`).
- Escrita atômica UTF-8 com retry curto no Windows e locks cross-platform com `filelock`.

---

## Documentação e créditos

- [CHANGELOG.md](CHANGELOG.md) — histórico de versões e roadmap público (SemVer).
- [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md) — dependências diretas, APIs/MCPs oficiais e inspirações conceituais.
- [docs/SOURCES_NOTES.md](docs/SOURCES_NOTES.md) — notas técnicas públicas sobre APIs, MCPs e armadilhas conhecidas.
- [AGENTS.md](AGENTS.md) — guia para agentes de IA e contribuidores.
- Licença: [MIT](LICENSE).
