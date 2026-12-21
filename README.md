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

**VagaXcore** (*Vaga Score* + *Vagas Core*): agregador local de vagas com triagem transparente e orientada a evidências.

[![CI](https://github.com/Taresu/vagaxcore/actions/workflows/ci.yml/badge.svg)](https://github.com/Taresu/vagaxcore/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-teal.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB.svg)](https://www.python.org/downloads/)

[English version](README.en.md) · [Licença MIT](LICENSE) · [Changelog](CHANGELOG.md) · [Contribuir](CONTRIBUTING.md) · [Segurança](SECURITY.md)

Buscar emprego ou estágio já exige tempo, planejamento, esforço e energia demais. Na era dos agentes de IA, esse desgaste escalou rapidamente: processos seletivos combinam filtros de **ATS** (*Applicant Tracking System*, sistema de rastreamento e triagem de candidatos) e critérios pouco transparentes, enquanto plataformas ficam saturadas por candidaturas em massa geradas automaticamente.

O **VagaXcore** existe para ajudar você a **separar o joio do trigo** sem alimentar esse ruído. Ele reúne vagas públicas em uma interface local (`http://127.0.0.1:7433`), faz um **raio-X transparente** dos requisitos reais frente ao seu currículo, sinaliza modalidade e data de publicação e organiza suas candidaturas **sem enviar seus dados para servidores de terceiros**, sem login obrigatório e sem bots de envio em massa.

<details>
<summary><strong>O que é um ATS? Definição, estatísticas reais e plataformas usadas hoje</strong></summary>

**ATS** (*Applicant Tracking System*, ou **Sistema de Rastreamento de Candidatos**) é o software que empresas e consultorias usam para receber currículos, extrair texto, aplicar perguntas eliminatórias, filtrar perfis por palavras-chave ou requisitos e organizar candidaturas em grande volume. Nem todo ATS "rejeita sozinho por robô", mas filtros rígidos e ranqueamentos pouco transparentes frequentemente deixam candidatos qualificados fora da vista de recrutadores humanos.

**O que mostram levantamentos, estudos e meta-análises verificáveis:**

- **Adoção em grandes empresas ([Jobscan](https://www.jobscan.co/blog/fortune-500-use-applicant-tracking-systems/)):** cerca de **97% a 99%** das empresas da Fortune 500 usam algum ATS (como Workday, Oracle/Taleo, SAP SuccessFactors, iCIMS e Greenhouse) para organizar e pesquisar candidaturas digitais.
- **Candidatos qualificados barrados por filtros rígidos ([Harvard Business School & Accenture, 2021](https://www.hbs.edu/faculty/publications/60682), *Hidden Workers: Untapped Talent*):** **88% dos empregadores** concordam que sistemas automatizados filtram candidatos qualificados em cargos de alta especialização, e **94%** concordam no caso de cargos de qualificação intermediária, por não casarem exatamente com os termos cadastrados na vaga.
- **Reação de candidatos a decisões algorítmicas ([Moritz et al., 2026](https://doi.org/10.1016/j.hrmr.2026.101135), *Human Resource Management Review*):** meta-análise com **30 estudos** (**10.601 participantes**, **591 tamanhos de efeito**) mostra que triagens algorítmicas reduzem a percepção de justiça procedimental, confiança e atratividade da empresa frente à avaliação humana.
- **Viés em triagem por modelos de linguagem ([Wilson & Caliskan, 2024](https://arxiv.org/abs/2407.20371), *AAAI/ACM AIES*):** em mais de **3 milhões de comparações currículo-vaga** com modelos de embeddings, nomes associados a pessoas brancas foram favorecidos em **85,1%** dos casos e nomes femininos em **11,1%**, com desvantagem interseccional acentuada para homens negros.
- **Opacidade e governança ([Hunkenschroer & Luetge, 2022](https://doi.org/10.1007/s10551-022-05049-6), revisão sistemática de 51 artigos; [Raghavan et al., 2020](https://arxiv.org/abs/1906.09208), *ACM FAT\*/FAccT*):** revisões acadêmicas apontam a falta de transparência ("caixa-preta") de algoritmos proprietários de triagem e defendem supervisão humana e auditoria independente.

**Plataformas que operam como ATS hoje:**
- **No Brasil:** [Gupy](https://www.gupy.io) (que incorporou a Kenoby), [Sólides](https://solides.com.br/) e [Quickin](https://www.quickin.io/) (todas coletadas via rotas públicas pelo VagaXcore).
- **Globais e vagas remotas de tecnologia:** [Workday](https://www.workday.com), [Greenhouse](https://www.greenhouse.com), [Lever](https://www.lever.co), [Ashby](https://www.ashbyhq.com), [SmartRecruiters](https://www.smartrecruiters.com), [iCIMS](https://www.icims.com), [Oracle Recruiting](https://www.oracle.com/human-capital-management/recruiting/) e SAP SuccessFactors.

Veja a análise completa, tabela de estudos e referências em [docs/ATS.md](docs/ATS.md).

</details>

### Visão geral das 5 telas locais

| Tela | O que resolve na prática |
| --- | --- |
| **Hoje** | Prioridades diárias de leitura, alertas de saúde das fontes e atalhos diretos para busca manual. |
| **Vagas** | Lista completa com filtros por texto, fonte, trilha, modalidade, faixa de Fit e estágio, ordenação por **Prioridade de ação** e o painel **Raio-X do Fit** em cada cartão. |
| **Candidaturas** | Quadro Kanban local (`Salvas`, `Prioridade`, `Candidatada`, `Entrevista`, `Proposta`, `Recusada`, `Arquivada`) com prazos, notas, feedback e calibração do funil. |
| **Mercado** | Panorama de lacunas técnicas ("O que estudar"), distribuição por trilha, modalidade, faixas de Fit, cobertura das fontes e motivos de descarte. |
| **Configurar** | Configuração inicial pelo navegador (redireciona automaticamente na primeira vez) e edição posterior de perfil, currículo (`.pdf`/`.txt`/`.md`), níveis desejados (estágio, trainee, júnior, pleno, sênior), modalidade (remoto, híbrido, presencial ou tanto faz), contrato (estágio, trainee, CLT, PJ ou tanto faz), trilhas, cidades e fontes sem editar YAML manualmente. |

## Capturas de tela

Interface local com **dados 100% fictícios** (exemplos `Alex Silva`, empresas e URLs ilustrativas) nos temas claro e escuro.

![Tela Hoje do VagaXcore em tema claro, com indicadores, atalhos de busca e prioridades do dia](docs/screenshots/hoje.png)

<details>
<summary><strong>Ver mais telas (Raio-X do Fit, Candidaturas Kanban, Mercado e Configurar)</strong></summary>

**Vagas com modal Raio-X do Fit (tema claro):** decomposição transparente dos 4 critérios do Fit (Requisitos /45, Área /20, Localização /20 e Nível /15).

![Modal de diagnóstico de Fit aberto sobre a tela de Vagas](docs/screenshots/vagas-diagnostico.png)

**Candidaturas: Kanban local (tema escuro):** acompanhamento de status, prazos, notas e retornos sem sair da máquina.

![Quadro Kanban de Candidaturas em tema escuro](docs/screenshots/candidaturas.png)

**Mercado e Lacunas (tema escuro):** skills mais pedidas fora do perfil, distribuição por trilha, modalidade e faixas de Fit.

![Painel de Mercado e Lacunas em tema escuro](docs/screenshots/mercado.png)

**Configurar (tema claro):** configuração inicial e edição de níveis, modalidade, contrato, trilhas, competências e fontes pelo navegador.

![Tela Configurar do VagaXcore em tema claro](docs/screenshots/configurar.png)

</details>

> [!NOTE]
> **Compatibilidade:** o VagaXcore é testado continuamente em uso real no **Linux Mint 22.3** (sem exigir Docker; suporte opcional com Docker Compose disponível abaixo). No **Ubuntu 24.04** e no **Windows**, apenas os testes automatizados rodam no CI (ainda sem validação manual em máquina física). Outras distribuições Linux (Debian, Fedora, Arch, Kali, entre outras) e macOS também tendem a funcionar normalmente; relatos de uso em outros ambientes são bem-vindos.

---

## Primeiros passos

**Currículo aceito:** PDF com texto extraível, TXT ou Markdown. Não há OCR integrado: fotos, PNG/JPG e PDFs digitalizados precisam de OCR local com revisão do texto antes da importação. PDFs com senha ou corrompidos são rejeitados. A importação também é interrompida se não houver texto ou competências reconhecidas pelo pacote, preservando os arquivos existentes. Em PDFs com colunas, fontes incomuns ou páginas mistas, a extração pode ser parcial; confira as competências importadas em `data/candidate_profile.yml`.

Antes de começar, você precisa apenas de duas ferramentas no computador:

- **[`git`](https://git-scm.com/doc):** ferramenta de controle de versão usada para baixar o repositório (se preferir, também é possível baixar o arquivo `.zip` diretamente no GitHub).
- **[`uv`](https://docs.astral.sh/uv/) (recomendado):** gerenciador de pacotes e ambientes Python mantido pela Astral. Ele cria um ambiente isolado apenas para este projeto e baixa automaticamente o Python 3.12+ caso você ainda não tenha instalado. Consulte a [documentação oficial de instalação do `uv`](https://docs.astral.sh/uv/getting-started/installation/).
- **Alternativa sem `uv`:** **[Python 3.12+](https://www.python.org/downloads/)** com os recursos nativos [`venv`](https://docs.python.org/3/library/venv.html) e [`pip`](https://pip.pypa.io/en/stable/).

<details>
<summary><strong>Linux ou macOS (Bash/Zsh): guia completo</strong></summary>

*(Testado continuamente em uso real no Linux Mint 22.3; Ubuntu 24.04 coberto apenas no CI automatizado, e demais distribuições Linux/macOS ainda não testados.)*

#### 1. Instalar o `uv` (caso ainda não esteja instalado)

Consulte também os métodos oficiais na [documentação do `uv`](https://docs.astral.sh/uv/getting-started/installation/).

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
# Alternativas via gerenciador de pacotes:
# brew install uv   (macOS ou Linuxbrew)
# pacman -S uv      (Arch Linux)
# pipx install uv   (se você já utiliza pipx)
```

Depois, abra um novo terminal ou execute `source ~/.local/bin/env` para que o comando `uv` fique disponível no `PATH`.

#### 2. Clonar, configurar e executar

```bash
git clone https://github.com/Taresu/vagaxcore.git
cd vagaxcore
uv sync

# Teste inicial com o currículo fictício incluído (ou informe o caminho do seu .pdf, .txt ou .md):
uv run vcore init --pack tech-br --cv examples/tech-junior/sample_cv.md
uv run vcore doctor
uv run vcore run
uv run vcore serve
```

Em seguida, abra **`http://127.0.0.1:7433`** no navegador.

Durante a configuração interativa (`vcore init`), pressione **Enter** para aceitar o valor padrão entre `[colchetes]` ou para pular campos marcados com `[Enter para pular]`.

#### Alternativa sem `uv` (`venv` e `pip`)

Se preferir usar apenas a biblioteca padrão do Python 3.12+ ([`venv`](https://docs.python.org/3/library/venv.html) e [`pip`](https://pip.pypa.io/en/stable/)):

```bash
git clone https://github.com/Taresu/vagaxcore.git
cd vagaxcore
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
vcore init --pack tech-br --cv examples/tech-junior/sample_cv.md
vcore doctor && vcore run && vcore serve
```

#### Agendamento diário no Linux (`systemd --user`)

Via [systemd timers](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html):

```bash
uv run vcore schedule install --time 08:30
uv run vcore schedule status
```

</details>

<details>
<summary><strong>Windows 11 (PowerShell): guia completo</strong></summary>

*(Coberto por testes automatizados no CI em Windows, ainda sem validação manual em máquina física.)*

#### 1. Instalar o `uv` (caso ainda não esteja instalado)

Consulte também os métodos oficiais na [documentação do `uv`](https://docs.astral.sh/uv/getting-started/installation/).

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
# Alternativa via winget:
# winget install --id=astral-sh.uv -e
```

Reabra o PowerShell após a instalação para atualizar o `PATH`.

#### 2. Clonar, configurar e executar

```powershell
git clone https://github.com/Taresu/vagaxcore.git
cd vagaxcore
uv sync

# Teste inicial com o currículo fictício incluído (ou informe o caminho do seu .pdf, .txt ou .md):
uv run vcore init --pack tech-br --cv examples\tech-junior\sample_cv.md
uv run vcore doctor
uv run vcore run
uv run vcore serve
```

Em seguida, abra **`http://127.0.0.1:7433`** no navegador.

Durante a configuração interativa (`vcore init`), pressione **Enter** para aceitar o valor padrão entre `[colchetes]` ou para pular campos marcados com `[Enter para pular]`.

#### Alternativa sem `uv` (`venv` e `pip`)

Se preferir usar apenas a biblioteca padrão do Python 3.12+ ([`venv`](https://docs.python.org/3/library/venv.html) e [`pip`](https://pip.pypa.io/en/stable/)):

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

#### Agendamento diário no Windows (Task Scheduler)

Via [Windows Task Scheduler](https://learn.microsoft.com/en-us/windows/win32/taskschd/task-scheduler-start-page):

```powershell
uv run vcore schedule install --time 08:30
uv run vcore schedule status
```

</details>

<details>
<summary><strong>Docker (opcional, isolado e sem instalar Python/uv)</strong></summary>

Se você já utiliza Docker, pode rodar o VagaXcore isolado (usuário *non-root*, filesystem `read_only`, `cap_drop: ALL`, `no-new-privileges` e bind restrito a `127.0.0.1:7433`).

No Linux, execute primeiro `export VAGAXCORE_UID=$(id -u) VAGAXCORE_GID=$(id -g)` no mesmo terminal para que os arquivos de `data/` pertençam ao seu usuário. No Windows com Docker Desktop e containers Linux, os valores padrão são suficientes; use `New-Item -ItemType Directory -Force data` no PowerShell no lugar de `mkdir -p data`.

```bash
mkdir -p data
docker compose build

# Configuração inicial com o currículo fictício incluído
# (para usar seu currículo real, copie para data/meu_cv.pdf e passe --cv /app/data/meu_cv.pdf):
docker compose run --rm vagaxcore init --pack tech-br --cv examples/tech-junior/sample_cv.md
docker compose run --rm vagaxcore doctor
docker compose run --rm vagaxcore run --no-open

# Subir a interface web local em segundo plano:
docker compose up -d
```

Em seguida, abra **`http://127.0.0.1:7433`** no navegador. Seus dados locais ficam persistidos apenas em `./data`.

Edite os arquivos de configuração diretamente em `./data`: a opção de abrir o editor do computador pela interface fica indisponível dentro do container. Para agendar coletas, configure o agendador do sistema hospedeiro para executar `docker compose run --rm vagaxcore run --no-open` na pasta do projeto. A imagem básica não inclui os extras opcionais `boards`/`playwright`; as fontes que dependem deles exigem uma imagem personalizada.

Para parar ou atualizar o container:

```bash
docker compose down
docker compose build --no-cache && docker compose up -d
```

</details>

<details>
<summary><strong>Próximos passos (Linux e Windows): estágio, coleta rápida, extras e desenvolvimento</strong></summary>

- **Testar o modo estágio** com o currículo fictício incluído:
  ```bash
  uv run vcore init --pack tech-br --cv examples/tech-estagio/sample_cv.md
  ```
- **Testar com foco em Segurança da Informação / Cibersegurança** (persona fictícia `examples/tech-seguranca/`):
  ```bash
  uv run vcore init --pack tech-br --cv examples/tech-seguranca/sample_cv.md
  ```
- **Executar uma coleta rápida de teste** (sem dependências extras):
  ```bash
  uv run vcore run --sources gupy,solides,programathor,meuhome --no-open
  ```
- **Instalar extras opcionais** ([`python-jobspy`](https://github.com/speedyapply/JobSpy) para Indeed/Glassdoor e [Playwright](https://playwright.dev/python/docs/intro) para páginas renderizadas por JavaScript):
  ```bash
  uv sync --extra all
  uv run playwright install chromium
  ```
- **Ambiente de desenvolvimento** (para quem for rodar `ruff` e `pytest` ou contribuir):
  ```bash
  uv sync --extra dev
  uv run ruff check src tests && uv run pytest -v
  ```
- **Atalhos de linha de comando:** tanto `vagaxcore` quanto `vcore` executam o mesmo CLI (`init`, `doctor`, `run`, `serve`, `schedule`).

</details>

<details>
<summary><strong>Acessar pelo celular (Wi-Fi local ou Tailscale)</strong></summary>

Por padrão, o VagaXcore escuta apenas em `127.0.0.1:7433` (somente no seu computador). Quando quiser consultar vagas, acompanhar o Kanban ou editar preferências pelo celular, existem duas opções seguras:

#### Opção 1: Mesmo Wi-Fi (rede local)

1. Descubra o IP local do computador na sua rede:
   - **Linux / macOS:** `hostname -I` (use o primeiro IP da sua rede, ex.: `192.168.x.x`)
   - **Windows (PowerShell):** `ipconfig` (campo `Endereço IPv4` do adaptador Wi-Fi/Ethernet)
2. Inicie o servidor escutando na rede local (sem alterar permanentemente o `data/config.yml`):
   ```bash
   uv run vcore serve --host 0.0.0.0 --port 7433
   ```
3. No navegador do celular (no mesmo Wi-Fi), abra `http://<IP-DO-COMPUTADOR>:7433`.
4. **Se o celular não conectar:** confira se o firewall do sistema (`ufw` no Linux ou Firewall do Windows) está bloqueando a porta `7433` na rede local. Ao terminar, encerre o servidor com `Ctrl+C`.

> **Wi-Fi compartilhado:** para exigir chave de acesso mesmo dentro da rede local, gere uma chave com `uv run vcore serve --new-key`, adicione `require_key_on_lan: true` em `server:` no seu `data/config.yml` e abra `http://<IP>:7433/?k=<CHAVE>` uma única vez no celular (o servidor grava um cookie `HttpOnly` assinado por HMAC válido por 90 dias). Rotas exclusivas de desktop (como abrir o editor local) continuam bloqueadas fora do computador.

#### Opção 2: Tailscale Serve (recomendado para uso contínuo e fora de casa, com HTTPS)

1. Mantenha o VagaXcore no padrão local (`127.0.0.1:7433`), sem expor na rede Wi-Fi:
   ```bash
   uv run vcore serve
   ```
2. Em outro terminal, exponha privadamente apenas para seus dispositivos autenticados via [Tailscale Serve](https://tailscale.com/kb/1312/serve):
   ```bash
   tailscale serve --bg 7433
   ```
3. Abra a URL HTTPS privada exibida (`https://<sua-maquina>.<sua-tailnet>.ts.net`) no celular com o app do Tailscale ativo.
4. Para desativar a exposição depois:
   ```bash
   tailscale serve reset
   ```

</details>

---

## Como o sistema funciona

<details>
<summary><strong>Por que o VagaXcore existe (ATS, ética na candidatura e composição do Fit)</strong></summary>

Processos seletivos em grande escala dependem de sistemas **ATS** (*Applicant Tracking Systems*), como Gupy, Sólides, Quickin, Workday e Greenhouse (veja definição, estudos e estatísticas verificadas em [docs/ATS.md](docs/ATS.md)).

Recrutadores, plataformas e candidatos já utilizam automação e IA em escala. Responder a um mercado saturado com mais envio em massa (*auto-apply*) ou preenchimento artificial de palavras-chave (*keyword stuffing*) piora o sinal para todos e coloca sua conta em risco. O **VagaXcore** parte do princípio oposto: usar automação **a favor da clareza, não do spam**, concentrando sua energia humana apenas nas vagas com aderência real:

- **Decisão sempre humana:** sem auto-apply e sem spam. Você escolhe cada vaga em que decide se inscrever.
- **Sem login obrigatório:** não inclui coleta autenticada do LinkedIn (`li_at`), evitando risco à sua conta.
- **Triagem transparente orientada a evidências:** o **Fit (0 a 100)** avalia a **vaga para o candidato**, nunca sendo um simulador oficial de algoritmos fechados de ATS nem uma pontuação punitiva de candidatos.

| Dimensão | Peso | O que avalia |
| --- | --- | --- |
| **Requisitos** | 0 a 45 | Proporção de termos técnicos reconhecidos na vaga com evidência registrada no seu perfil (com suavização para anúncios curtos). |
| **Área / Trilha** | 0 a 20 | Correspondência entre o título ou escopo da vaga e seus cargos-alvo (com normalização de flexões de gênero em português). |
| **Localização** | 0 a 20 | Aderência geográfica parametrizada por cidade/região metropolitana, estado, trabalho remoto ou fora da região. |
| **Nível / Senioridade** | 0 a 15 | Alinhamento com o modo escolhido (`estágio`, `júnior/trainee` ou `pleno`), aplicando tetos quando a vaga foge do alvo. |

</details>

<details>
<summary><strong>Fontes integradas, modos de senioridade e Pack Tech Brasil</strong></summary>

- **Fontes públicas sem login:** API do portal Gupy, [MCP público oficial de candidatos da Sólides](https://solides.com.br/lp/mcp-solides-vagas/), Quickin (sitemap incremental e JSON-LD), LinkedIn público (guest), Catho, Indeed BR e Glassdoor (via extra opcional [`python-jobspy`](https://github.com/speedyapply/JobSpy)), ProgramaThor, Trampos.co e MeuHome. Detalhes técnicos e limitações conhecidas ficam em [docs/SOURCES_NOTES.md](docs/SOURCES_NOTES.md).
- **Descoberta opcional BYOK (`.env`):** busca de publicações públicas de contratação no LinkedIn (`linkedin_posts`) usando sua própria chave Tavily, Serper ou Brave.
- **Modos de senioridade prontos:**
  - **Formado / Júnior** (`examples/tech-junior/`): júnior/trainee = 15/15, pleno = 10/15, sênior/especialista limitados a 60 e estágios excluídos.
  - **Estágio** (`examples/tech-estagio/`): `only_internships: true`, curva invertida (estágio = 15/15, pleno/sênior limitados) e varredura `vacancy_type_internship` na Gupy.
- **Pack Tech Brasil (`packs/tech-br.yml`):** sinônimos PT/EN e queries dedicadas para Backend, Frontend, Fullstack, Mobile, Cloud/DevOps, Dados/IA, QA e Segurança da Informação / Cibersegurança (SOC/Blue Team, CSIRT/Resposta a Incidentes, AppSec, DevSecOps, Pentest/Red Team, Cloud Security, Gestão de Vulnerabilidades, IAM, GRC/ISO 27001/LGPD, Segurança de Redes e AI Security), exclusões de ruído não-Tech (como segurança do trabalho, patrimonial, privada, prevenção de perdas e controlador de acesso) e atalhos rápidos de busca.

</details>

<details>
<summary><strong>Personalize ou faça um fork para a sua realidade</strong></summary>

Cada carreira tem suas particularidades. O VagaXcore foi feito sob licença **MIT** justamente para você adaptar sem travas:

- **Ajustes rápidos no seu uso local:** edite `data/config.yml` (cargos-alvo, cidades, fontes ativas e exclusões) e `data/candidate_profile.yml` (suas competências e evidências reais).
- **Quer mudar as regras de busca, filtros ou critérios de pontuação (ou levar para outra área fora de Tech)?** Clique em **Fork** no GitHub para manter sua própria versão adaptada, ou crie um plugin/pack separado usando os pontos de extensão oficiais (`entry_points` e hooks documentados em [docs/SCHEMAS.md](docs/SCHEMAS.md)).
- Se alguma melhoria puder ajudar outras pessoas na busca por emprego, Pull Requests são muito bem-vindos (veja [CONTRIBUTING.md](CONTRIBUTING.md)).

</details>

<details>
<summary><strong>Uso opcional com agentes de IA</strong></summary>

O VagaXcore funciona de forma independente pelo terminal e pelo navegador. Caso deseje utilizar assistentes de código como Claude Code, Codex ou Antigravity no seu clone local, os arquivos [AGENTS.md](AGENTS.md) e [CLAUDE.md](CLAUDE.md) definem diretrizes para refinar evidências reais em `data/candidate_profile.yml` sem inventar competências e sem expor `data/` ou `.env`.

</details>

<details>
<summary><strong>Segurança e privacidade</strong></summary>

- **Execução local por padrão:** o servidor escuta apenas em `127.0.0.1:7433` (zero exposição na rede).
- **Cabeçalhos endurecidos:** `X-Robots-Tag: noindex`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `CSP: frame-ancestors 'self'` e `Cache-Control: no-store` nas rotas `/api/`.
- **Proteção XSS em links externos:** URLs de vagas são validadas para aceitar apenas `http://` e `https://` (`safe_http_url`), bloqueando esquemas como `javascript:` e `data:`. Descrições passam por escape HTML antes de destacar termos.
- **Proteção contra SSRF:** a resolução opcional de páginas do empregador (`--resolve-employer`) bloqueia `localhost`, `.local`, `.internal`, loopback e faixas de IP privadas, link-local e reservadas.
- **Acesso remoto privado opcional:** caso o usuário decida expor apenas para dispositivos próprios via [Tailscale Serve](https://tailscale.com/kb/1312/serve) (`100.64.0.0/10`), o servidor oferece cookie assinado via HMAC (`vcore serve --new-key`), limite de tentativas e validação de origem contra CSRF (`Origin` / `Sec-Fetch-Site`).
- **Persistência confiável:** escrita atômica em UTF-8 com retry curto no Windows e locks multiplataforma com [`filelock`](https://py-filelock.readthedocs.io/en/latest/).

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
