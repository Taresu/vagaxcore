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
                  Local-First · Sem Login · Open Source (MIT)
</pre>

</div>

**VagaXcore** (*Vaga Score* + *Vagas Core*) é um **agregador local de vagas open source** para o Brasil com **triagem transparente (ATS-aware)**, foco em **Tecnologia e Cibersegurança**, painel **Kanban** de candidaturas e execução 100% na sua máquina (`http://127.0.0.1:7433`), sem login obrigatório e sem bots de envio em massa.

[![CI](https://github.com/Taresu/vagaxcore/actions/workflows/ci.yml/badge.svg)](https://github.com/Taresu/vagaxcore/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Taresu/vagaxcore?color=0f766e&label=Release)](https://github.com/Taresu/vagaxcore/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-teal.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB.svg)](https://www.python.org/downloads/)

[English version](README.en.md) · [Visão geral](#visão-geral) · [Instalar](#primeiros-passos) · [Como funciona](#como-funciona) · [Arquitetura](#estrutura-e-arquitetura-do-projeto) · [ATS](#o-que-é-um-ats-e-por-que-isso-importa) · [FAQ](#perguntas-frequentes-faq) · [Segurança](#segurança-e-privacidade)

```mermaid
mindmap
  root((VagaXcore))
    Busca
      Gupy, Sólides e Quickin
      LinkedIn público e Catho
      Indeed e outras fontes
    Avalia
      Remove texto oculto
      Junta vagas repetidas
      Fit de 0 a 100 explicado
    Organiza
      Hoje e Vagas
      Kanban de candidaturas
      Lacunas do mercado
    Protege
      Dados no seu computador
      Sem login obrigatório
      Você decide onde se candidatar
```

## Visão geral

Buscar emprego ou estágio já exige tempo, planejamento e energia demais. Na era dos agentes de IA, esse desgaste aumentou: empresas filtram grandes volumes com sistemas **ATS**, enquanto plataformas ficam saturadas por candidaturas automáticas em massa.

O **VagaXcore** ajuda você a **separar o joio do trigo** sem alimentar esse ruído: coleta vagas públicas de plataformas como **Gupy, Sólides, Quickin, LinkedIn público, Catho, Indeed, Glassdoor, ProgramaThor, Trampos.co e MeuHome**, higieniza texto oculto e tentativas de *prompt injection*, compara os requisitos reais com o seu currículo e organiza suas candidaturas localmente.

![Tela Hoje do VagaXcore: agregador local de vagas com pontuação de Fit (0 a 100), filtros, atalhos para Gupy e LinkedIn e prioridades do dia](docs/screenshots/hoje.png)

### As 5 telas locais

| Tela | O que resolve na prática |
| --- | --- |
| <img src="docs/icons/hoje.svg" width="16" height="16" alt="" align="absmiddle"> **Hoje** | Prioridades diárias de leitura, alertas de saúde das fontes e atalhos diretos para busca manual. |
| <img src="docs/icons/vagas.svg" width="16" height="16" alt="" align="absmiddle"> **Vagas** | Lista completa com filtros por texto, fonte, trilha, modalidade, faixa de Fit e estágio, selo `+N cidade(s)` para anúncios multi-cidade, ordenação por **Prioridade de ação** e painel **Raio-X do Fit**. |
| <img src="docs/icons/candidaturas.svg" width="16" height="16" alt="" align="absmiddle"> **Candidaturas** | Quadro Kanban local (`Salvas`, `Prioridade`, `Candidatada`, `Entrevista`, `Proposta`, `Recusada`, `Arquivada`) com prazos, notas, feedback e calibração do funil. |
| <img src="docs/icons/mercado.svg" width="16" height="16" alt="" align="absmiddle"> **Mercado** | Panorama de lacunas técnicas ("O que estudar"), distribuição por trilha, modalidade, faixas de Fit, cobertura das fontes e motivos de descarte. |
| <img src="docs/icons/configurar.svg" width="16" height="16" alt="" align="absmiddle"> **Configurar** | Configuração inicial pelo navegador (redireciona automaticamente na primeira vez) e edição posterior de currículo (`.pdf`/`.txt`/`.md`), níveis (estágio, trainee, júnior, pleno, sênior), modalidade (remoto, híbrido, presencial ou tanto faz), contrato (estágio, trainee, CLT, PJ ou tanto faz), trilhas, cidades e fontes. |

<details>
<summary><strong>Ver mais telas (Raio-X do Fit, Candidaturas Kanban, Mercado e Configurar)</strong></summary>

**Vagas com modal Raio-X do Fit (tema claro):** decomposição transparente dos 4 critérios do Fit (Requisitos /45, Área /20, Localização /20 e Nível /15).

![Modal Raio-X do Fit do VagaXcore aberto sobre a lista de vagas, detalhando requisitos, área, localização e nível](docs/screenshots/vagas-diagnostico.png)

**Candidaturas: Kanban local (tema escuro):** acompanhamento de status, prazos, notas e retornos sem sair da máquina.

![Quadro Kanban local de candidaturas do VagaXcore em tema escuro](docs/screenshots/candidaturas.png)

**Mercado e Lacunas (tema escuro):** competências mais pedidas fora do perfil, distribuição por trilha, modalidade e faixas de Fit.

![Painel de Mercado e Lacunas do VagaXcore em tema escuro com gráficos por trilha e modalidade](docs/screenshots/mercado.png)

**Configurar (tema claro):** configuração inicial e edição de níveis, modalidade, contrato, trilhas, competências e fontes pelo navegador.

![Tela Configurar do VagaXcore em tema claro com importação de currículo e seleção de preferências](docs/screenshots/configurar.png)

</details>

> **Dados das capturas:** todas as imagens exibem dados 100% fictícios (`Alex Silva`, empresas e URLs ilustrativas).
>
> **Compatibilidade:** testado continuamente em uso real no **Linux Mint 22.3** (com ou sem Docker). No **Ubuntu 24.04** e no **Windows 11**, apenas a suíte automatizada roda no CI (ainda sem validação manual em máquina física). Outras distribuições Linux e macOS também tendem a funcionar.

---

## Por que usar o VagaXcore

### Comparação prática

| Critério | VagaXcore | Bots de auto-apply | Planilhas manuais | ATS corporativos (Gupy, Workday) |
| --- | --- | --- | --- | --- |
| **Execução local e privacidade** | Sim (100% na sua máquina) | Geralmente em nuvem | Sim | Não (dados no servidor da empresa) |
| **Envio automático em massa** | Não (decisão sempre humana) | Sim (alto ruído e risco) | Não | Não se aplica |
| **Pede login / cookie do LinkedIn** | Não (zero `li_at`) | Frequentemente sim | Não | Conta obrigatória por plataforma |
| **Transparência do critério** | Total (`Raio-X do Fit` aberto) | Baixa ou inexistente | Manual | Algoritmo proprietário fechado |
| **Custo e licença** | Gratuito (MIT, open source) | Em geral pago | Gratuito | Gratuito para candidato |

### O que é um ATS e por que isso importa

**ATS** (*Applicant Tracking System*, ou **Sistema de Rastreamento de Candidatos**) é o software usado por departamentos de RH e consultorias para receber currículos, extrair texto, aplicar perguntas eliminatórias, filtrar perfis por critérios ou palavras-chave e organizar processos seletivos em grande volume.

<details>
<summary><strong>Ver estudos sobre triagem automática e plataformas ATS no Brasil e no mundo</strong></summary>

Evidências públicas verificadas mostram por que depender apenas do envio em massa prejudica quem procura emprego:

- **Adoção quase universal ([Jobscan](https://www.jobscan.co/blog/fortune-500-use-applicant-tracking-systems/)):** cerca de **97% a 99%** das empresas da Fortune 500 usam algum ATS (como Workday, Oracle/Taleo, SAP SuccessFactors, iCIMS e Greenhouse).
- **Perda de candidatos qualificados ([Harvard Business School & Accenture, 2021](https://www.hbs.edu/faculty/publications/60682)):** **88% dos empregadores** concordam que sistemas automatizados filtram candidatos qualificados em alta especialização (e **94%** em qualificação intermediária) por não casarem exatamente com os termos cadastrados.
- **Impacto na percepção de justiça ([Moritz et al., 2026](https://doi.org/10.1016/j.hrmr.2026.101135), *Human Resource Management Review*):** meta-análise de **30 estudos** (**10.601 participantes**, **591 tamanhos de efeito**) indica menor percepção de justiça, confiança e atratividade em triagens algorítmicas frente à avaliação humana.

- **Viés em triagem por modelos de linguagem ([Wilson & Caliskan, 2024](https://arxiv.org/abs/2407.20371), *AAAI/ACM AIES*):** em mais de **3 milhões de comparações currículo-vaga**, modelos de embeddings favoreceram nomes associados a pessoas brancas em **85,1%** dos casos e nomes femininos em **11,1%**, com desvantagem interseccional acentuada para homens negros.
- **Opacidade e governança ([Hunkenschroer & Luetge, 2022](https://doi.org/10.1007/s10551-022-05049-6), revisão sistemática de 51 artigos; [Raghavan et al., 2020](https://arxiv.org/abs/1906.09208), *ACM FAT\*/FAccT*):** destacam a natureza de "caixa-preta" de algoritmos comerciais e defendem auditoria independente e supervisão humana.
- **Plataformas ATS no Brasil:** [Gupy](https://www.gupy.io) (incorporou a Kenoby), [Sólides](https://solides.com.br/) e [Quickin](https://www.quickin.io/) (todas coletadas via rotas públicas pelo VagaXcore).
- **Plataformas ATS globais e remotas:** [Workday](https://www.workday.com), [Greenhouse](https://www.greenhouse.com), [Lever](https://www.lever.co), [Ashby](https://www.ashbyhq.com), [SmartRecruiters](https://www.smartrecruiters.com), [iCIMS](https://www.icims.com), [Oracle Recruiting](https://www.oracle.com/human-capital-management/recruiting/) e SAP SuccessFactors.

Leia o guia completo e a tabela comparativa em [docs/ATS.md](docs/ATS.md).

</details>

### O que o VagaXcore faz e o que não faz

| O que faz | O que não faz |
| --- | --- |
| Coleta pública sem login e enriquece anúncios com cache local (`fetch_detail()`). | Não faz auto-apply nem envio em massa de currículos. |
| Higieniza HTML oculto, caracteres invisíveis e *prompt injection* (`posting_guard`). | Não faz *keyword stuffing* desonesto nem inventa habilidades. |
| Agrupa vagas idênticas em várias cidades no cartão de maior Fit (`+N cidade(s)`). | Não usa login ou cookies autenticados do LinkedIn (`li_at`). |
| Avalia **a vaga para você** (0 a 100) com critérios abertos e preferências editáveis. | Não simula algoritmos proprietários fechados de ATS nem pontua candidatos. |
| Lê PDF com texto selecionável, DOCX, TXT e Markdown localmente e checa legibilidade. | Não possui OCR integrado para fotos ou PDFs escaneados. |

---

## Primeiros passos

Antes de começar, tenha instalado:

- **[`git`](https://git-scm.com/doc):** para clonar o repositório (ou baixe o `.zip` diretamente no GitHub).
- **[`uv`](https://docs.astral.sh/uv/) (recomendado):** gerenciador Python mantido pela Astral que isola dependências e baixa Python 3.12+ automaticamente ([guia oficial de instalação](https://docs.astral.sh/uv/getting-started/installation/)).
- **Alternativa sem `uv`:** **[Python 3.12+](https://www.python.org/downloads/)** com [`venv`](https://docs.python.org/3/library/venv.html) e [`pip`](https://pip.pypa.io/en/stable/).

**Currículo aceito:** PDF com texto extraível, **DOCX (Word)**, TXT ou Markdown. Ao importar na tela **Configurar**, o VagaXcore executa também um **checklist local de legibilidade** (texto selecionável, seções, contato/links, sinais de tabelas ou caixas de texto e evidências concretas) sem enviar o arquivo para nenhum servidor. PDFs escaneados como imagem, com senha ou corrompidos são rejeitados (e a importação é interrompida se nenhuma competência do pack for reconhecida, preservando seus dados existentes). Em PDFs com colunas ou fontes incomuns, revise as competências importadas em `data/candidate_profile.yml` ou na tela **Configurar**.

**Caminho mais rápido (configuração pelo navegador):** após instalar as dependências (`uv sync`), basta executar `uv run vcore serve` e abrir **`http://127.0.0.1:7433`**. Na primeira execução, o VagaXcore redireciona automaticamente para **`/configurar`**, onde você pode importar seu currículo e escolher área (`tech-br` ou `design-br`), níveis, modalidade, contrato, trilhas, cidades e fontes sem usar YAML ou comandos extras.

<details>
<summary><strong>Baixei o <code>.zip</code> (sem Git e sem terminal)</strong></summary>

1. **Extraia o arquivo `.zip`** para uma pasta simples (por exemplo, `Documentos\vagaxcore-main`).
2. **Inicie com um clique:**
   - **Windows 11:** dê dois cliques em **`iniciar-windows.bat`**.
   - **macOS ou Linux:** execute `./iniciar-mac-linux.sh` (ou dê dois cliques se o sistema permitir executar scripts).
3. Na primeira vez, o script instala o `uv` automaticamente (se não estiver instalado), baixa as dependências e abre **`http://127.0.0.1:7433`** no navegador.
4. Na tela **Configurar**, escolha o pack da sua área (**Design (`design-br`)** ou **Tecnologia (`tech-br`)**), importe seu currículo (`.pdf`, `.txt` ou `.md`) ou preencha as preferências e clique em **Salvar preferências**.
5. Clique em **Buscar vagas agora** na própria tela web (sem precisar digitar comandos). Mantenha a janela do script aberta enquanto usar o VagaXcore.

> **Para atualizar depois:** use o botão **Atualizar agora** na tela **Hoje**. Seus dados são preservados.

</details>

<details>
<summary><strong>Linux ou macOS (Bash/Zsh): guia completo</strong></summary>

*(Testado continuamente no Linux Mint 22.3; Ubuntu 24.04 coberto apenas no CI automatizado, e demais distros Linux/macOS ainda sem validação manual.)*

### 1. Instalar o `uv` (se necessário)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
# Alternativas via gerenciador de pacotes:
# brew install uv   (macOS ou Linuxbrew)
# pacman -S uv      (Arch Linux)
# pipx install uv   (se já utiliza pipx)
```

Abra um novo terminal ou execute `source ~/.local/bin/env` para atualizar o `PATH`.

### 2. Clonar, configurar e executar

```bash
git clone https://github.com/Taresu/vagaxcore.git
cd vagaxcore
uv sync

# Opção A (recomendada): configurar tudo pelo navegador
uv run vcore serve
# Abra http://127.0.0.1:7433 (redireciona para /configurar na primeira vez)

# Opção B: configurar pelo terminal com o currículo fictício incluído (ou o seu .pdf/.txt/.md)
uv run vcore init --pack tech-br --cv examples/tech-junior/sample_cv.md
uv run vcore doctor
uv run vcore run
uv run vcore serve
```

### Alternativa sem `uv` (`venv` e `pip`)

```bash
git clone https://github.com/Taresu/vagaxcore.git
cd vagaxcore
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
vcore init --pack tech-br --cv examples/tech-junior/sample_cv.md
vcore doctor && vcore run && vcore serve
```

### Agendamento automático no Linux (`systemd --user`)

Via [systemd timers](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html) (também configurável na seção **5. Agendamento automático** da tela `/configurar` no computador local):

```bash
# Frequências disponíveis: daily, weekdays, every_12h, every_6h ou weekly (com --weekday mon..sun)
uv run vcore schedule install --frequency daily --time 08:30
uv run vcore schedule install --frequency every_12h --time 08:30 --dry-run
uv run vcore schedule status
uv run vcore schedule remove
```

</details>

<details>
<summary><strong>Windows 11 (PowerShell): guia completo</strong></summary>

*(Coberto por testes automatizados no CI em Windows, ainda sem validação manual em máquina física.)*

### 1. Instalar o `uv` (se necessário)

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
# Alternativa via winget:
# winget install --id=astral-sh.uv -e
```

Reabra o PowerShell após a instalação para atualizar o `PATH`.

### 2. Clonar, configurar e executar

```powershell
git clone https://github.com/Taresu/vagaxcore.git
cd vagaxcore
uv sync

# Opção A (recomendada): configurar tudo pelo navegador
uv run vcore serve
# Abra http://127.0.0.1:7433 (redireciona para /configurar na primeira vez)

# Opção B: configurar pelo terminal com o currículo fictício incluído (ou o seu .pdf/.txt/.md)
uv run vcore init --pack tech-br --cv examples\tech-junior\sample_cv.md
uv run vcore doctor
uv run vcore run
uv run vcore serve
```

### Alternativa sem `uv` (`venv` e `pip`)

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

### Agendamento automático no Windows (Task Scheduler)

Via [Windows Task Scheduler](https://learn.microsoft.com/en-us/windows/win32/taskschd/task-scheduler-start-page) (também configurável na seção **5. Agendamento automático** da tela `/configurar` no computador local):

```powershell
# Frequências disponíveis: daily, weekdays, every_12h, every_6h ou weekly (com --weekday mon..sun)
uv run vcore schedule install --frequency daily --time 08:30
uv run vcore schedule install --frequency weekdays --time 08:30 --dry-run
uv run vcore schedule status
uv run vcore schedule remove
```

</details>

<details>
<summary><strong>Docker (opcional, isolado e sem instalar Python/uv)</strong></summary>

Roda isolado com usuário *non-root*, filesystem `read_only`, `cap_drop: ALL`, `no-new-privileges` e bind restrito a `127.0.0.1:7433`.

No Linux, execute primeiro `export VAGAXCORE_UID=$(id -u) VAGAXCORE_GID=$(id -g)` no mesmo terminal para manter a posse correta de `data/`. No Windows com Docker Desktop, os valores padrão bastam (use `New-Item -ItemType Directory -Force data` no PowerShell).

```bash
mkdir -p data
docker compose build

# Configuração inicial com currículo fictício (para usar o seu, copie para data/meu_cv.pdf e passe --cv /app/data/meu_cv.pdf):
docker compose run --rm vagaxcore init --pack tech-br --cv examples/tech-junior/sample_cv.md
docker compose run --rm vagaxcore doctor
docker compose run --rm vagaxcore run --no-open

# Subir a interface web local em segundo plano:
docker compose up -d
```

Abra **`http://127.0.0.1:7433`** no navegador. Os dados ficam persistidos apenas em `./data`. A imagem básica não inclui os extras opcionais `boards`/`playwright`.

```bash
docker compose down
docker compose build --no-cache && docker compose up -d
```

</details>

<details>
<summary><strong>Próximos passos: personas de teste, coleta rápida, extras e desenvolvimento</strong></summary>

- **Testar modo estágio** (`examples/tech-estagio/`):
  ```bash
  uv run vcore init --pack tech-br --cv examples/tech-estagio/sample_cv.md
  ```
- **Testar foco em Segurança da Informação / Cibersegurança** (`examples/tech-seguranca/`):
  ```bash
  uv run vcore init --pack tech-br --cv examples/tech-seguranca/sample_cv.md
  ```
- **Executar uma coleta rápida de teste** (sem dependências extras):
  ```bash
  uv run vcore run --sources gupy,solides,programathor,meuhome --no-open
  ```
- **Instalar extras opcionais** ([`python-jobspy`](https://github.com/speedyapply/JobSpy) para Indeed/Glassdoor e [Playwright](https://playwright.dev/python/docs/intro) para renderização JS):
  ```bash
  uv sync --extra all
  uv run playwright install chromium
  ```
- **Ambiente de desenvolvimento** (`ruff` e `pytest`):
  ```bash
  uv sync --extra dev
  uv run ruff check src tests && uv run pytest -v
  ```
- **Atalhos CLI:** `vagaxcore` e `vcore` executam o mesmo comando (`init`, `doctor`, `run`, `serve`, `update`, `schedule`).

</details>

<details>
<summary><strong>Acessar pelo celular (Wi-Fi local ou Tailscale)</strong></summary>

Por padrão, o VagaXcore escuta apenas em `127.0.0.1:7433` (somente no computador). Para consultar vagas, atualizar o Kanban ou editar preferências pelo celular:

### Opção 1: Mesmo Wi-Fi (rede local)

1. Descubra o IP local do computador:
   - **Linux / macOS:** `hostname -I` (ex.: `192.168.x.x`)
   - **Windows (PowerShell):** `ipconfig` (campo `Endereço IPv4`)
2. Inicie o servidor na rede local:
   ```bash
   uv run vcore serve --host 0.0.0.0 --port 7433
   ```
3. No celular (mesmo Wi-Fi), abra `http://<IP-DO-COMPUTADOR>:7433`.
4. Se não conectar, confira o firewall (`ufw` no Linux ou Firewall do Windows) para a porta `7433`. Ao terminar, pare com `Ctrl+C`.

> **Wi-Fi compartilhado:** gere uma chave com `uv run vcore serve --new-key`, adicione `require_key_on_lan: true` em `server:` no `data/config.yml` e abra `http://<IP>:7433/?k=<CHAVE>` uma vez no celular (cookie `HttpOnly` assinado via HMAC por 90 dias).

### Opção 2: Tailscale Serve (recomendado fora de casa, com HTTPS)

1. Mantenha o VagaXcore local em `127.0.0.1:7433`:
   ```bash
   uv run vcore serve
   ```
2. Em outro terminal, publique apenas para seus dispositivos via [Tailscale Serve](https://tailscale.com/kb/1312/serve):
   ```bash
   tailscale serve --bg 7433
   ```
3. Adicione o domínio exibido em `server.allowed_hosts` no `data/config.yml` (ex.: `allowed_hosts: ["sua-maquina.sua-tailnet.ts.net"]`) e reinicie o servidor (hosts desconhecidos são bloqueados por padrão contra *DNS rebinding*).
4. Abra a URL HTTPS exibida no celular com o Tailscale ativo. Para desativar: `tailscale serve reset`.

</details>

<details>
<summary><strong>Como atualizar para uma nova versão</strong></summary>

A partir da **v0.4.0**, o próprio VagaXcore se atualiza. Antes de trocar qualquer arquivo, ele confere o download, copia seus dados para `data/backups` e, se a versão nova não iniciar, volta para a anterior.

| Como você instalou | Como atualizar |
| --- | --- |
| **`.zip`** ou **Git** | Botão **Atualizar agora** na tela **Hoje** ou em **Configurar > Atualizações**, ou `uv run vcore update` no terminal |
| **Pacote Python** | O mesmo botão, ou `vcore update` |
| **Docker** | `git pull --ff-only && docker compose up -d --build` na pasta do projeto |

O botão só aparece no computador em que o VagaXcore está instalado. Pelo celular você vê apenas o aviso.

> **Vem de uma versão anterior à v0.4.0?** Com Git, rode `git pull --ff-only && uv sync`. Com `.zip`, baixe o novo arquivo, extraia em outra pasta e copie a pasta **`data/`** antiga para dentro dela. Isso só é necessário uma vez.

### Verificar agora

Em **Configurar > Atualizações**, clique em **Verificar agora**, ou rode `uv run vcore update --check`.

### Onde o aviso aparece

A consulta ao GitHub acontece no máximo 1 vez a cada 24 horas, e cada lugar avisa sem repetir o outro:

- **Tela Hoje:** uma faixa, que você pode ocultar até a próxima versão. Nas outras telas, só um selo **Atualizar** no menu (no celular, um ponto sobre a engrenagem).
- **Terminal:** no máximo uma vez por dia em `vcore run`, e sempre em `vcore doctor`.
- **Notificação do sistema:** uma por versão, depois de uma coleta agendada.
- **GitHub:** clique em **Watch > Custom > Releases** ou assine o feed `https://github.com/Taresu/vagaxcore/releases.atom`.

### Desativar a verificação automática

Defina `check_updates: false` no `data/config.yml` ou exporte `VAGAXCORE_NO_UPDATE_CHECK=1` no ambiente. O botão **Verificar agora** continua funcionando.

</details>

---

## Como funciona

```text
Fontes públicas -> posting_guard (sanitização) -> Deduplicação + agrupamento multi-cidade
-> Filtros (nível, modalidade, contrato, janela) -> Frescor -> Fit (0 a 100) -> Telas locais
```

### Estrutura e arquitetura do projeto

<details>
<summary><strong>Ver as pastas do projeto</strong></summary>

```text
vagaxcore/
├── src/vagaxcore/
│   ├── cli.py           # CLI vagaxcore / vcore: init, doctor, run, serve, update e schedule
│   ├── pipeline.py      # Orquestração: coleta, posting_guard, dedup, filtros, Fit e saída
│   ├── core/            # Config, cache, filelock, posting_guard, frescor, saúde, plugins e agendador
│   ├── sources/         # Coletores públicos sem login, BYOK linkedin_posts, modalidade e employer_page
│   ├── scoring/         # Motor de Fit 0 a 100 por nível, scorer.py e semantic.py
│   ├── onboarding/      # Leitura local de CV (.pdf/.txt/.md) e assistente vcore init
│   └── web/             # Servidor Flask endurecido, CSS/JS e templates das 5 telas
├── packs/
│   ├── tech-br.yml      # Pack curado PT/EN de Tecnologia e Cibersegurança
│   └── design-br.yml    # Pack curado PT/EN de Design (UX/UI, Gráfico, Branding, Motion, Research)
├── examples/            # Personas fictícias: tech-junior, tech-estagio, tech-seguranca e design-ux-ui
├── docs/                # Guias ATS.md, DESIGN.md, SCHEMAS.md, SOURCES_NOTES.md, ícones e capturas
├── tests/               # Suíte pytest: motor, segurança, fontes, setup e plugins
├── iniciar-windows.bat  # Atalho de duplo clique para quem baixou o .zip no Windows
├── iniciar-mac-linux.sh # Atalho de início rápido para macOS e Linux
├── Dockerfile           # Imagem isolada opcional (non-root, read_only)
├── docker-compose.yml   # Execução local via container em 127.0.0.1:7433
└── data/                # Criada em execução (ignorada pelo Git): perfil, vagas e candidaturas
```

</details>

### Composição transparente do Fit (0 a 100)

O **Fit** avalia a **vaga para o candidato** com base em evidências reais registradas em `data/candidate_profile.yml`, sem bônus opacos e sem alegar simular algoritmos fechados de ATS:

<details>
<summary><strong>Ver os quatro critérios e seus pesos</strong></summary>

| Dimensão | Peso | O que avalia |
| --- | --- | --- |
| **Requisitos** | 0 a 45 | Proporção de termos técnicos reconhecidos na vaga com evidência no seu perfil (com suavização para anúncios curtos). |
| **Área / Trilha** | 0 a 20 | Correspondência entre título/escopo e cargos-alvo (títulos `fullstack` explícitos têm prioridade; flexões de gênero em português são normalizadas). |
| **Localização** | 0 a 20 | Aderência geográfica configurada por cidade/região metropolitana, estado, trabalho remoto ou fora da região. |
| **Nível / Senioridade** | 0 a 15 | Alinhamento com os níveis selecionados (`estágio`, `trainee`, `júnior`, `pleno` e/ou `sênior`), dando 15/15 a qualquer nível marcado nas preferências. |

</details>

Você também pode restringir **modalidade preferida** (`remoto`, `híbrido`, `presencial` ou `tanto faz`) e **tipo de contrato** (`estágio`, `trainee`, `CLT`, `PJ` ou `tanto faz`). Anúncios que omitem esses campos continuam visíveis para evitar falsos negativos.

### Fontes públicas, modos de senioridade e Pack Tech Brasil

<details>
<summary><strong>Ver fontes, personas de teste e packs</strong></summary>

- **Fontes públicas sem login:** API do portal Gupy, [MCP público oficial de candidatos da Sólides](https://solides.com.br/lp/mcp-solides-vagas/), Quickin (sitemap incremental e JSON-LD), LinkedIn público (guest), Catho, Indeed BR e Glassdoor (via [`python-jobspy`](https://github.com/speedyapply/JobSpy)), ProgramaThor, Trampos.co e MeuHome. Detalhes e limitações ficam em [docs/SOURCES_NOTES.md](docs/SOURCES_NOTES.md).
- **Enriquecimento com cache:** `fetch_detail()` busca detalhes adicionais em Gupy, Sólides e Catho (apenas domínios permitidos) e reutiliza cache persistente em `data/cache/job_details_cache.json`.
- **`+ Analisar vaga avulsa` (vagas externas):** nas telas **Hoje** e **Vagas**, cole qualquer vaga recebida por WhatsApp, indicação ou LinkedIn para ver na hora o Fit (0 a 100), termos cobertos, gaps, `scope_alerts` e selos neutros, com opção de salvar em `data/manual_jobs.json` e no Kanban.
- **Descoberta opcional BYOK (`.env`):** publicações públicas no LinkedIn (`linkedin_posts`) usando sua própria chave Tavily, Serper ou Brave.
- **4 personas fictícias prontas para teste:**
  - **Formado / Júnior** (`examples/tech-junior/`): backend/fullstack júnior em São Paulo.
  - **Estágio** (`examples/tech-estagio/`): `only_internships: true`, curva invertida e varredura `vacancy_type_internship` na Gupy.
  - **Segurança da Informação / Cibersegurança** (`examples/tech-seguranca/`): roteamento automático para `query_tiers: ["security"]` cobrindo SOC/Blue Team, CSIRT, AppSec, DevSecOps, Pentest/Red Team, Cloud Security, Vulnerabilidades, IAM, GRC e Segurança de Redes.
  - **Design UX/UI & Gráfico** (`examples/design-ux-ui/`): usando `packs/design-br.yml` (Belo Horizonte / Remoto), cobrindo UX/UI, Product Design, Gráfico/Visual, Branding, Motion/3D, Social Media e UX Research.
- **Packs disponíveis (`packs/`):**
  - **`tech-br.yml`:** mais de 500 habilidades (550+ contando certificações) em 8 trilhas Tech e Cibersegurança, incluindo AWS/Azure/GCP/Oracle, IA e Agentes de IA (MCP, RAG, LLMs, bancos vetoriais), Pacote Office/Excel/Power Platform, frameworks e documentação, além de `ambiguous_terms`, `scope_alerts` (suporte geral, comercial/social media, rotinas administrativas/SAC) e selos neutros (**`Plantão / Escala`**, **`Possui teste técnico`**, **`Exige CNH / Viagens`**).
  - **`design-br.yml`:** sinônimos PT/EN para 6 trilhas de Design (Figma, Adobe Creative Cloud, Design Systems, Branding, Motion, Research), `meuhome.areas: ["Design"]`, `programathor` desativado por padrão, exclusões contra falsos positivos (sobrancelhas, unhas, cílios, interiores, moda), alertas de desvio/acúmulo de função (`scope_alerts` para Social Media/métricas, copy/roteiro e vídeo/captação) e selo neutro **`Pede portfólio`** sem penalizar o Fit.

</details>

### Personalize ou faça um fork

Sob licença **MIT**, você pode adaptar o VagaXcore livremente:

- **No uso local:** edite pela tela **Configurar** ou direto em `data/config.yml` e `data/candidate_profile.yml`.
- **Para mudar regras de busca, filtros ou levar para outra profissão:** faça um **Fork** no GitHub ou crie um plugin/pack usando os pontos de extensão oficiais (`entry_points` e hooks documentados em [docs/SCHEMAS.md](docs/SCHEMAS.md)).
- Pull Requests com melhorias úteis para outras pessoas são bem-vindos (veja [CONTRIBUTING.md](CONTRIBUTING.md)).

### Uso opcional com agentes de IA

O VagaXcore roda de forma independente no terminal e no navegador. Ao usar assistentes de código como Claude Code, Codex ou Antigravity no seu clone local, [AGENTS.md](AGENTS.md) e [CLAUDE.md](CLAUDE.md) orientam a trabalhar apenas com evidências reais em `data/candidate_profile.yml`, sem inventar competências e sem expor `data/` ou `.env`.

### Segurança e privacidade

<details>
<summary><strong>Ver as proteções em detalhe</strong></summary>

- **Local por padrão:** escuta apenas em `127.0.0.1:7433` (zero exposição na rede).
- **Cabeçalhos endurecidos:** `X-Robots-Tag: noindex`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `CSP: frame-ancestors 'self'` e `Cache-Control: no-store` nas rotas `/api/`.
- **Higienização de anúncios (`posting_guard`):** remove HTML oculto, comentários, caracteres Unicode invisíveis de ofuscação e diretivas explícitas de *prompt injection* antes da pontuação e exibição.
- **Proteção XSS, upload e SSRF:** links restritos a `http://`/`https://`, escape HTML antes do destaque de termos, upload de currículo mapeado para nomes fixos em diretório temporário (5 MB máx.) e resolução opcional `--resolve-employer` bloqueando hosts e faixas de IP internos/reservados.
- **Acesso remoto privado e CSRF:** suporte a [Tailscale Serve](https://tailscale.com/kb/1312/serve) com cookie HMAC, limite de tentativas e checagem de `Origin` / `Sec-Fetch-Site`.
- **Persistência confiável:** escrita atômica em UTF-8 e locks multiplataforma via [`filelock`](https://py-filelock.readthedocs.io/en/latest/).

</details>

---

## Perguntas frequentes (FAQ)

<details>
<summary><strong>O que é o VagaXcore?</strong></summary>

O VagaXcore é um agregador e triador local de vagas gratuito e de código aberto (licença MIT). Ele coleta oportunidades públicas no Brasil, calcula um índice transparente de aderência (Fit de 0 a 100) entre cada vaga e o seu currículo e oferece um Kanban local de candidaturas, sem enviar seus dados para servidores de terceiros.

</details>

<details>
<summary><strong>O que é um ATS (Applicant Tracking System)?</strong></summary>

ATS (*Applicant Tracking System*, ou Sistema de Rastreamento de Candidatos) é o software que empresas usam para receber currículos, extrair texto, aplicar perguntas eliminatórias e filtrar ou ordenar candidaturas em alto volume, como Gupy, Sólides, Quickin, Workday e Greenhouse. Veja definições, estudos e estatísticas verificadas em [docs/ATS.md](docs/ATS.md).

</details>

<details>
<summary><strong>O VagaXcore envia meu currículo para algum servidor?</strong></summary>

Não. Tudo roda localmente no seu computador (ou no seu próprio container Docker), e seus arquivos ficam apenas na pasta `data/` (ignorada pelo Git). O programa só faz requisições de leitura às fontes públicas de vagas configuradas (e, se você ativar manualmente uma chave BYOK no `.env`, ao provedor de busca escolhido).

</details>

<details>
<summary><strong>O VagaXcore faz candidatura automática (auto-apply) ou usa minha conta do LinkedIn?</strong></summary>

Não. O VagaXcore exclui propositalmente robôs de candidatura em massa e raspagem autenticada do LinkedIn (`li_at`), para evitar spam e proteger a sua conta. A coleta do LinkedIn é feita apenas em rotas públicas (sem login) e a decisão de se candidatar é sempre humana.

</details>

<details>
<summary><strong>O Fit (0 a 100) simula o algoritmo da Gupy ou de outro ATS?</strong></summary>

Não. O Fit não é simulador oficial de algoritmos proprietários nem uma nota punitiva para o candidato. Ele faz o caminho inverso: uma triagem local transparente que avalia se a **vaga faz sentido para você**, somando Requisitos (/45), Área (/20), Localização (/20) e Nível (/15).

</details>

<details>
<summary><strong>Quais formatos de currículo são aceitos? Funciona com PDF escaneado?</strong></summary>

O VagaXcore aceita PDF com texto selecionável, TXT e Markdown (`.md`). Não há OCR integrado: fotos, PNG/JPG e PDFs digitalizados precisam passar por OCR local e revisão antes da importação. PDFs protegidos por senha ou corrompidos são recusados preservando os dados já salvos.

</details>

<details>
<summary><strong>Preciso saber programar ou usar o terminal para configurar?</strong></summary>

Não para o dia a dia. Após instalar as dependências e iniciar o servidor (`uv run vcore serve`), a tela **`/configurar`** abre automaticamente no navegador para importar o currículo e ajustar níveis, modalidade, contrato, trilhas, cidades e fontes sem editar YAML manualmente.

</details>

<details>
<summary><strong>Posso adaptar o VagaXcore para outra profissão fora de Tecnologia?</strong></summary>

Sim. O projeto é MIT e desacoplado por *domain packs* (`packs/`), schemas versionados e pontos de extensão (`entry_points`). Você pode fazer um fork para adaptar filtros e sinônimos à sua área ou publicar um pack separado seguindo [docs/SCHEMAS.md](docs/SCHEMAS.md).

</details>

---

## Documentação de referência e créditos

- [docs/ATS.md](docs/ATS.md): o que é um ATS, estudos, meta-análises, estatísticas verificadas e plataformas reais.
- [CHANGELOG.md](CHANGELOG.md): histórico de versões e roadmap público (SemVer).
- [docs/DESIGN.md](docs/DESIGN.md): identidade conceitual, marca, paleta de cores e diretrizes visuais.
- [docs/SCHEMAS.md](docs/SCHEMAS.md): schemas versionados (`config.yml`, `jobs.json`), plugins (`entry_points`) e hooks de extensão.
- [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md): dependências diretas, APIs/MCPs oficiais e inspirações conceituais.
- [docs/SOURCES_NOTES.md](docs/SOURCES_NOTES.md): notas técnicas públicas sobre fontes, APIs e limitações verificadas.
- [AGENTS.md](AGENTS.md): guia técnico para contribuidores e agentes locais.
- Licença: [MIT](LICENSE).
