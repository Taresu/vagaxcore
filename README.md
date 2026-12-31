<div align="center">

<img src="src/vagaxcore/web/static/favicon.svg" width="88" height="88" alt="Logo do VagaXcore">

# VagaXcore

</div>

**VagaXcore** (*Vaga Score* + *Vagas Core*) é um **agregador local de vagas**, gratuito e open source, para o Brasil. Ele reúne vagas de várias plataformas, mostra quanto cada uma combina com o seu currículo e organiza suas candidaturas em um **Kanban**. Tudo roda no seu computador, sem login obrigatório e sem envio automático de currículos.

Gaste seu tempo nas vagas que fazem sentido para você, e entenda por que as outras não fazem.

As empresas usam um **ATS** (sistema de recrutamento) para organizar candidatos. O VagaXcore é como um ATS do seu lado: reúne as vagas, mostra quanto cada uma combina com você e acompanha suas candidaturas. Ele não simula o ATS das empresas nem dá pontos a uma plataforma por ser ela.

<div align="center">

[![CI](https://github.com/Taresu/vagaxcore/actions/workflows/ci.yml/badge.svg)](https://github.com/Taresu/vagaxcore/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/Taresu/vagaxcore?color=0f766e&label=Release)](https://github.com/Taresu/vagaxcore/releases/latest) [![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-teal.svg)](LICENSE) [![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB.svg)](https://www.python.org/downloads/)

### [Conhecer e instalar](https://vagaxcore.thales-salata.dev/)

Disponível para Windows, macOS e Linux

---

[Visão geral](#visão-geral) · [Instalar](#primeiros-passos) · [Por que usar](#por-que-usar-o-vagaxcore) · [Como funciona](#como-funciona) · [Desenvolvimento](#desenvolvimento) · [Segurança](#segurança-e-privacidade) · [FAQ](#perguntas-frequentes-faq) · [Como ajudar](#como-ajudar)

[Read in English](README.en.md)

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/telas/hoje-escuro.webp">
  <img src="site/telas/hoje.webp" alt="Tela Hoje do VagaXcore: vagas do dia ordenadas pelo Fit (0 a 100), com prazo, data de publicação e atalhos para Gupy e LinkedIn">
</picture>

## Visão geral

Buscar emprego ou estágio já exige tempo, planejamento e energia demais. Na era dos agentes de IA, esse desgaste aumentou: empresas filtram grandes volumes com sistemas **ATS**, enquanto plataformas ficam saturadas por candidaturas automáticas em massa.

O **VagaXcore** ajuda você a **separar o joio do trigo** sem alimentar esse ruído: coleta vagas públicas de plataformas como **Gupy, Sólides, Quickin, LinkedIn público, Catho, Indeed, Glassdoor, ProgramaThor, Trampos.co e MeuHome**, remove texto escondido nos anúncios, compara os requisitos com o seu currículo e organiza suas candidaturas.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"git0": "#334155", "gitBranchLabel0": "#ffffff", "cScale1": "#1d64a8", "cScaleLabel1": "#ffffff", "cScaleInv1": "#1d64a8", "cScale2": "#b45309", "cScaleLabel2": "#ffffff", "cScaleInv2": "#b45309", "cScale3": "#7c4a9e", "cScaleLabel3": "#ffffff", "cScaleInv3": "#7c4a9e", "cScale4": "#0f766e", "cScaleLabel4": "#ffffff", "cScaleInv4": "#0f766e"}}}%%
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

### Por que os dados ficam com você

Um currículo junta nome, telefone, e-mail e histórico profissional, e quem procura vaga entrega isso a muitas empresas e plataformas, sem saber como cada uma guarda.

Em 2025, dois pesquisadores entraram no sistema de um chatbot de contratação do McDonald's com usuário e senha `123456`. Com uma segunda falha, [relataram ter acesso a dados de mais de 64 milhões de candidaturas](https://ian.sh/mcdonalds). A fornecedora [corrigiu em poucas horas e contesta a dimensão](https://www.paradox.ai/blog/responsible-security-update): diz que a maioria dos registros não tinha dados pessoais, que só cinco pessoas tiveram informações vistas e que nada vazou.

Por isso o VagaXcore é *local-first*, ou seja, guarda tudo no seu computador: não existe um servidor nosso com currículos para alguém invadir. Isso não resolve tudo. Seu computador continua precisando de cuidado, e o que você envia ao se candidatar fica com a empresa.

### De onde vem cada ponto

Abra a **Nota detalhada** de qualquer vaga para ver os quatro critérios, o que falta no seu perfil e os alertas, como o de acúmulo de função.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/telas/raio-x-escuro.webp">
  <img src="site/telas/raio-x.webp" alt="Nota detalhada de uma vaga: requisitos 45 de 45, área 20 de 20, localização 20 de 20, nível 15 de 15 e um alerta de acúmulo de função com suporte de TI">
</picture>

No [site](https://vagaxcore.thales-salata.dev/), há um exemplo interativo e simplificado: marque o que você sabe e veja a nota mudar. Ele usa só seis termos e supõe área, cidade e nível ideais, que no app também mudam a nota.

### As 5 telas locais

| Tela | O que resolve na prática |
| --- | --- |
| <img src="docs/icons/hoje.svg" width="16" height="16" alt="" align="absmiddle"> **Hoje** | Curadoria estratégica das **10 principais vagas** com motivo da escolha (`Por que está em Hoje`), alertas de saúde das fontes e atalhos agrupados por plataforma. |
| <img src="docs/icons/vagas.svg" width="16" height="16" alt="" align="absmiddle"> **Vagas** | Lista completa com filtros padrão das suas preferências, modo estrito opcional, nível, trilha, modalidade, contrato, faixa de Fit, inglês e acúmulo de função, selo `+N cidade(s)`, ordenação por **Prioridade de ação** e painel **Nota detalhada**. O botão **+ Analisar vaga avulsa** também aceita `.pdf`, `.docx`, `.txt` ou `.md`. |
| <img src="docs/icons/candidaturas.svg" width="16" height="16" alt="" align="absmiddle"> **Candidaturas** | Quadro Kanban horizontal local (`Salvas`, `Prioridade`, `Candidatada`, `Entrevista`, `Proposta`, `Recusada`, `Arquivada`) com arrastar e soltar (com **Desfazer**), busca, filtros, modal de detalhes, prazos, notas e calibração do funil. |
| <img src="docs/icons/mercado.svg" width="16" height="16" alt="" align="absmiddle"> **Mercado** | Panorama de lacunas técnicas ("O que suas vagas mais pedem"), distribuição por trilha, modalidade, faixas de Fit, cobertura das fontes e motivos de descarte. |
| <img src="docs/icons/configurar.svg" width="16" height="16" alt="" align="absmiddle"> **Configurar** | Abas internas (**Perfil e busca**, **Sistema e coleta**, **Sobre e atualizações**) com duas opções intercambiáveis (**Subir currículo (CV)** ou **Escolher opções pelo sistema**), inglês/Excel, modo estrito, fontes, agendamento, atualizações e **Aparência e cores** (12 paletas claro/escuro). Abre sozinha na primeira vez. |

Na configuração inicial, **Sua área** define o universo da busca; **Especialidade que mais interessa** ajusta o Fit. Ela indica interesse, não domínio: não é preciso ter experiência nela. Por exemplo, Design com UX/UI continua buscando vagas de Design gráfico, marca, vídeo, redes sociais e pesquisa UX. A especialidade escolhida pode receber 20 pontos de área; as demais recebem 10 e continuam na lista, respeitando os outros filtros. Selecionar a área não acrescenta competências ao currículo.

<details>
<summary><strong>Ver mais telas (Candidaturas, Mercado, Configurar e Aparência)</strong></summary>

**Candidaturas:** a etapa, o prazo e as notas de cada candidatura, sem sair da sua máquina.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/telas/candidaturas-escuro.webp">
  <img src="site/telas/candidaturas.webp" alt="Quadro Kanban de candidaturas com as colunas Salvas, Prioridade, Candidatada e Entrevista">
</picture>

**Mercado:** o que as vagas mais pedem e você ainda não tem, além da distribuição por trilha, modalidade e Fit.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/telas/mercado-escuro.webp">
  <img src="site/telas/mercado.webp" alt="Tela Mercado, com gráficos do que estudar, das trilhas, das modalidades e das faixas de Fit">
</picture>

**Configurar:** envie o currículo ou escolha as opções pelo navegador.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/telas/configurar-escuro.webp">
  <img src="site/telas/configurar.webp" alt="Tela Configurar, com as opções Subir currículo (CV) e Escolher opções pelo sistema">
</picture>

**Aparência:** 12 paletas de cor, no tema claro ou escuro.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/telas/aparencia-escuro.webp">
  <img src="site/telas/aparencia.webp" alt="Aba Sistema e coleta, com o seletor de tema e as 12 paletas de cor">
</picture>

</details>

> **Dados das capturas:** todas as imagens exibem dados 100% fictícios (`Alex Silva`, empresas e URLs ilustrativas).
>
> **Compatibilidade:** testado em uso real no **Linux Mint 22.3** (com ou sem Docker) e no **Windows 11**. No **Ubuntu 24.04**, no **Windows** e no **macOS**, a suíte automatizada, a instalação e a atualização rodam no CI. Outras distribuições Linux também tendem a funcionar.

---

## Primeiros passos

### Pelo site

[**vagaxcore.thales-salata.dev**](https://vagaxcore.thales-salata.dev/) tem o download, o passo a passo de cada sistema e uma explicação de como tudo funciona.

> Na primeira abertura, o **Windows** e o **macOS** podem mostrar um aviso, porque o arquivo veio da internet e não tem assinatura paga. No Windows, clique em **Mais informações** e em **Executar assim mesmo**. No macOS, vá em **Ajustes do Sistema > Privacidade e Segurança** e clique em **Abrir Mesmo Assim**.

### Pelo terminal

Com [Git](https://git-scm.com/downloads) e [uv](https://docs.astral.sh/uv/getting-started/installation/), que também cuida do Python:

```bash
git clone https://github.com/Taresu/vagaxcore.git
cd vagaxcore
uv sync
uv run vxcore serve
```

Abra **`http://127.0.0.1:7433`**. Na primeira vez, a tela **Configurar** pede sua área, seu currículo e suas preferências.

<details>
<summary><strong>Python sem <code>uv</code></strong></summary>

Com Python 3.12 ou mais novo, crie um ambiente com `python3 -m venv .venv` (no Windows, `py -m venv .venv`), ative-o, rode `pip install -e .` e depois `vxcore serve`.

</details>

<details>
<summary><strong>Docker</strong></summary>

1. Baixe o projeto e entre na pasta:
   ```bash
   git clone https://github.com/Taresu/vagaxcore.git
   cd vagaxcore
   mkdir -p data
   ```
2. Só no Linux, para a pasta `data/` continuar sendo sua:
   ```bash
   export VAGAXCORE_UID=$(id -u) VAGAXCORE_GID=$(id -g)
   ```
3. Inicie:
   ```bash
   docker compose up -d --build
   ```
4. Abra **`http://127.0.0.1:7433`** e configure pelo navegador. Para parar, use `docker compose down`.

O container roda sem privilégios de administrador e só aceita conexões do próprio computador, que por isso abre sem chave. Se você abrir a porta para a rede ou usar `docker run`, veja a opção `VAGAXCORE_TRUST_CONTAINER_GATEWAY` em [`docker-compose.yml`](docker-compose.yml): sem ela, todo acesso pede a chave guardada em `data/.access_key`. A imagem não inclui os extras `boards` e `playwright`.

</details>

<details>
<summary><strong>Configurar e buscar sem abrir o navegador</strong></summary>

```bash
uv run vxcore init --pack tech-br --cv examples/tech-junior/sample_cv.md
uv run vxcore doctor
uv run vxcore run
```

O exemplo usa um currículo fictício. Troque `tech-junior` por `tech-estagio`, `tech-seguranca` ou, com `--pack design-br`, `design-ux-ui`.

`vxcore` e `vagaxcore` são o mesmo comando.

</details>

### No dia a dia

<details>
<summary><strong>Quais currículos funcionam?</strong></summary>

PDF com texto selecionável, Word (`.docx`), TXT ou Markdown. PDF escaneado como imagem ou com senha não funciona. Se o seu PDF tem colunas, confira as competências na tela **Configurar** depois de importar.

Ao importar, a tela também mostra uma lista de pontos que facilitam ou atrapalham a leitura do arquivo. Tudo acontece no seu computador.

</details>

<details>
<summary><strong>Buscar vagas automaticamente todos os dias</strong></summary>

1. Abra **Configurar > Sistema e coleta > Agendamento automático**.
2. Escolha a frequência e o horário.
3. Clique em **Ativar agendamento**.

Funciona no Windows, no macOS e no Linux. Pelo terminal:

```bash
# Frequências: daily, weekdays, every_12h, every_6h ou weekly (com --weekday mon..sun)
uv run vxcore schedule install --frequency daily --time 08:30
uv run vxcore schedule status
uv run vxcore schedule remove
```

</details>

<details>
<summary><strong>Acessar pelo celular (Wi-Fi local ou Tailscale)</strong></summary>

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/telas/hoje-celular-escuro.webp">
  <img src="site/telas/hoje-celular.webp" width="260" alt="Tela Hoje no celular">
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/telas/candidaturas-celular-escuro.webp">
  <img src="site/telas/candidaturas-celular.webp" width="260" alt="Tela Candidaturas no celular">
</picture>

</div>

Por padrão, o VagaXcore escuta apenas em `127.0.0.1:7433` (somente no computador). Para consultar vagas, atualizar o Kanban ou editar preferências pelo celular:

### Opção 1: Mesmo Wi-Fi (rede local)

1. Descubra o IP local do computador:
   - **Linux / macOS:** `hostname -I` (ex.: `192.168.x.x`)
   - **Windows (PowerShell):** `ipconfig` (campo `Endereço IPv4`)
2. Inicie o servidor na rede local:
   ```bash
   uv run vxcore serve --host 0.0.0.0 --port 7433
   ```
3. No computador, abra **Configurar > Sistema e coleta** e gere um código de pareamento (vale 5 minutos e só uma vez). No celular (mesmo Wi-Fi), abra `http://<IP-DO-COMPUTADOR>:7433/parear` e digite o código. Depois, o celular fica liberado por 90 dias com um cookie `HttpOnly` assinado via HMAC. O botão **Desconectar todos os aparelhos**, na mesma tela, tira o acesso de todos de uma vez.
4. Se não conectar, confira o firewall (`ufw` no Linux ou Firewall do Windows) para a porta `7433`. Ao terminar, pare com `Ctrl+C`.

> **Chave de acesso:** por padrão, outros aparelhos sempre precisam da chave, porque qualquer pessoa no mesmo Wi-Fi poderia abrir seu perfil e suas candidaturas. A chave fica só no computador. Se ele não tiver navegador para gerar o código, `uv run vxcore serve --new-key` mostra um link com a chave. Para desligar a exigência em uma rede só sua, adicione `require_key_on_lan: false` em `server:` no `data/config.yml`. Para sair da rede local, o VagaXcore usa o servidor [Waitress](https://docs.pylonsproject.org/projects/waitress/) em vez do servidor de desenvolvimento do Flask.

### Opção 2: Tailscale Serve (recomendado fora de casa, com HTTPS)

1. Mantenha o VagaXcore local em `127.0.0.1:7433`:
   ```bash
   uv run vxcore serve
   ```
2. Em outro terminal, publique apenas para seus dispositivos via [Tailscale Serve](https://tailscale.com/kb/1312/serve):
   ```bash
   tailscale serve --bg 7433
   ```
3. Adicione o domínio exibido em `server.allowed_hosts` no `data/config.yml` (ex.: `allowed_hosts: ["sua-maquina.sua-tailnet.ts.net"]`) e reinicie o servidor (hosts desconhecidos são bloqueados por padrão contra *DNS rebinding*).
4. Com o Tailscale ativo, abra `https://<seu-dominio>/parear` no celular e digite o código gerado em **Configurar > Sistema e coleta**. Para desativar: `tailscale serve reset`.

</details>

<details>
<summary><strong>Como atualizar para uma nova versão</strong></summary>

A partir da **v0.4.0**, o próprio VagaXcore se atualiza. Antes de trocar qualquer arquivo, ele confere o arquivo baixado pelo código SHA-256 que o GitHub informa e, nas versões que trazem a chave pública do autor, pela assinatura minisign feita fora do GitHub (se algo não conferir, nada muda; em instalações com Git, quem confere é o próprio Git), copia seus dados para `data/backups` e, se a versão nova não iniciar, volta para a anterior.

| Como você instalou | Como atualizar |
| --- | --- |
| **`.zip`** ou **Git** | Botão **Atualizar agora** na tela **Hoje** ou em **Configurar > Sobre e atualizações**, ou `uv run vxcore update` no terminal |
| **Pacote Python** | O mesmo botão, ou `vxcore update` |
| **Docker** | `git pull --ff-only && docker compose up -d --build` na pasta do projeto |

O botão só aparece no computador em que o VagaXcore está instalado. Pelo celular você vê apenas o aviso.

> **Vem de uma versão anterior à v0.4.0?** Com Git, rode `git pull --ff-only && uv sync`. Com `.zip`, baixe o novo arquivo, extraia em outra pasta e copie a pasta **`data/`** antiga para dentro dela. Isso só é necessário uma vez.

### Verificar agora

Em **Configurar > Sobre e atualizações**, clique em **Verificar agora**, ou rode `uv run vxcore update --check`.

### Onde o aviso aparece

A consulta ao GitHub acontece no máximo 1 vez a cada 24 horas, e cada lugar avisa sem repetir o outro:

- **Tela Hoje:** uma faixa, que você pode ocultar até a próxima versão. Nas outras telas, só um selo **Atualizar** no menu (no celular, um ponto sobre a engrenagem).
- **Terminal:** no máximo uma vez por dia em `vxcore run`, e sempre em `vxcore doctor`.
- **Notificação do sistema:** uma por versão, depois de uma coleta agendada.
- **GitHub:** clique em **Watch > Custom > Releases** ou assine o feed `https://github.com/Taresu/vagaxcore/releases.atom`.

### Desativar a verificação automática

Defina `check_updates: false` no `data/config.yml` ou exporte `VAGAXCORE_NO_UPDATE_CHECK=1` no ambiente. O botão **Verificar agora** continua funcionando.

</details>

<details>
<summary><strong>Como desinstalar</strong></summary>

Se você ativou buscas agendadas, abra **Configurar > Sistema e coleta** e clique em **Desativar** antes. Senão, o agendamento continua no sistema. Depois:

| Como você instalou | O que fazer |
| --- | --- |
| **Instalador do Windows** | Em **Configurações > Aplicativos > Aplicativos instalados**, desinstale o **VagaXcore**. Os seus dados ficam em `%LOCALAPPDATA%\VagaXcore` |
| **`.zip`** ou **Git** | Feche o VagaXcore e apague a pasta dele, que inclui os seus dados |
| **Pacote Python** | `pip uninstall vagaxcore` (ou `uv pip uninstall vagaxcore`). Os seus dados ficam na pasta `data/` de onde você rodava o comando |
| **Docker** | `docker compose down --rmi local` na pasta do projeto, e depois apague a pasta |

O currículo, as vagas e as candidaturas ficam na pasta **`data/`**. Copie essa pasta antes, se quiser guardar tudo. Para apagar tudo, apague também o que sobrou da pasta. Nada fica em servidor do projeto.

</details>

### Desenvolvimento

```bash
uv sync --extra dev
uv run ruff check src tests && uv run pytest -v
uv run vxcore run --sources gupy,solides,programathor,meuhome --no-open  # coleta rápida
```

Para Indeed e Glassdoor ([`python-jobspy`](https://github.com/speedyapply/JobSpy)) e páginas dinâmicas ([Playwright](https://playwright.dev/python/docs/intro)), rode `uv sync --extra all` e `uv run playwright install chromium`.

O fluxo de contribuição está em [CONTRIBUTING.md](CONTRIBUTING.md), e os pontos de extensão, em [docs/SCHEMAS.md](docs/SCHEMAS.md).

---

## Por que usar o VagaXcore

### Comparação prática

| Critério | VagaXcore | Bots de auto-apply | Planilhas manuais | ATS corporativos (Gupy, Workday) |
| --- | --- | --- | --- | --- |
| **Execução local e privacidade** | Sim (100% na sua máquina) | Geralmente em nuvem | Sim | Não (dados no servidor da empresa) |
| **Envio automático em massa** | Não (decisão sempre humana) | Sim (alto ruído e risco) | Não | Não se aplica |
| **Pede login / cookie do LinkedIn** | Não (zero `li_at`) | Frequentemente sim | Não | Conta obrigatória por plataforma |
| **Transparência do critério** | Total (`Nota detalhada` aberta) | Baixa ou inexistente | Manual | Algoritmo proprietário fechado |
| **Custo e licença** | Gratuito (AGPL-3.0, open source) | Em geral pago | Gratuito | Gratuito para candidato |

### O que é um ATS e por que isso importa

**ATS** (*Applicant Tracking System*, ou **Sistema de Rastreamento de Candidatos**) é o software usado por departamentos de RH e consultorias para receber currículos, extrair texto, aplicar perguntas eliminatórias, filtrar perfis por critérios ou palavras-chave e organizar processos seletivos em grande volume.

> **65% das contratações feitas na Gupy saem dos 10 primeiros currículos ordenados pela IA**, segundo a [própria empresa](https://www.gupy.io/blog/gaia-inteligencia-artificial-gupy).
>
> Ninguém precisa reprovar você: basta que a leitura pare antes do seu currículo. Quem recruta vê o motivo da posição de cada pessoa. Não encontramos página da Gupy que mostre isso a quem se candidatou. Ficar fora dos 10 primeiros não quer dizer que você não serve para a vaga: com muitos candidatos, gente qualificada também fica de fora. O número não vem com método nem amostra, e também pode indicar que a ordem acerta. Veja [o que significa estar no topo](docs/ATS.md#o-que-significa-estar-no-topo).

**Um currículo não resolve todas as plataformas.** Na Gupy, o currículo do perfil é um só para todas as vagas e entra na ordenação da IA. O texto do Apresente-se muda a cada vaga, [não é avaliado pela IA](<https://suporte-candidatos.gupy.io/s/article/Como-personalizar-sua-candidatura?language=pt_BR>) e vai para o RH. Não dá para saber o que pesou em cada decisão, então vale cuidar dos dois. Veja [como preparar cada campo](docs/ATS.md#cada-plataforma-pede-informações-diferentes-prepare-cada-uma).

<details>
<summary><strong>Ver estudos sobre triagem automática e plataformas ATS no Brasil e no mundo</strong></summary>

Estudos revisados por pares, lidos por inteiro:

- **Pessoas seguem a IA enviesada ([Wilson, Sim, Gueorguieva & Caliskan, 2025](https://doi.org/10.1609/aies.v8i3.36749), *AAAI/ACM AIES*):** em um experimento com **528 pessoas**, quem recebeu sugestões de uma IA com preferência racial seguiu essa preferência em até **90%** das vezes. Sem IA, as escolhas foram iguais entre os grupos.
- **Menos tempo de leitura com recomendações de IA ([Wilson e outros, 2026](https://doi.org/10.1145/3805689.3812381), *ACM FAccT*):** uma reanálise do **mesmo experimento de 2025** encontrou associação entre recomendações e menos tempo de leitura. A condição sem IA vinha sempre primeiro; parte da diferença pode ser prática com a tarefa. Não é uma confirmação independente nem demonstra que só a IA causou a diferença. Os números e as páginas estão em [docs/ATS.md](docs/ATS.md).
- **Viés em triagem por modelos de linguagem ([Wilson & Caliskan, 2024](https://doi.org/10.1609/aies.v7i1.31748), *AAAI/ACM AIES*):** com base em mais de **3 milhões de comparações currículo-vaga**, **85,1%** dos testes estatísticos de viés racial em três modelos de embeddings favoreceram nomes associados a pessoas brancas, com desvantagem interseccional acentuada para homens negros. O resultado depende dos nomes: com nomes de frequência parecida nos textos de referência, o padrão se inverteu.
- **Automatizar não elimina viés ([Köchling & Wehner, 2020](https://doi.org/10.1007/s40685-020-00134-w), *Business Research*):** revisão de **36 artigos**, em sua maioria não empíricos, sobre discriminação e justiça em decisões algorítmicas no RH. Discute riscos nos dados e recomenda transparência e auditoria humana; não calcula uma taxa geral de rejeição por ATS.
- **Pouca transparência dos fornecedores ([Raghavan, Barocas, Kleinberg & Levy, 2020](https://doi.org/10.1145/3351095.3372828), *ACM FAT\**):** ao analisar **18 fornecedores** de avaliação algorítmica de candidatos, os autores encontraram pouca informação pública sobre como as ferramentas são validadas e testadas contra viés.
- **Plataformas ATS no Brasil:** [Gupy](https://www.gupy.io) (incorporou a Kenoby), [Sólides](https://solides.com.br/) e [Quickin](https://www.quickin.io/) (todas coletadas via rotas públicas pelo VagaXcore).
- **Plataformas ATS globais e remotas:** [Workday](https://www.workday.com), [Greenhouse](https://www.greenhouse.com), [Lever](https://www.lever.co), [Ashby](https://www.ashbyhq.com), [SmartRecruiters](https://www.smartrecruiters.com), [iCIMS](https://www.icims.com), [Oracle Recruiting](https://www.oracle.com/human-capital-management/recruiting/) e SAP SuccessFactors.

Leia o guia completo e a tabela comparativa em [docs/ATS.md](docs/ATS.md). Este e outros guias também estão [no site, com busca](https://vagaxcore.thales-salata.dev/guias/).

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

## Como funciona

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#0f766e", "primaryTextColor": "#ffffff", "primaryBorderColor": "#0d5d56", "lineColor": "#64748b"}}}%%
flowchart LR
    A[Coleta] --> B[Limpeza]
    B --> C[Deduplicação]
    C --> D[Filtros]
    D --> E[Fit]
    E --> F[Telas]
```

1. **Coleta** (`sources/`): lê as fontes públicas escolhidas, sem login.
2. **Limpeza** (`posting_guard`): remove texto escondido e tentativas de *prompt injection* dos anúncios.
3. **Deduplicação:** junta vagas repetidas, inclusive a mesma vaga em várias cidades.
4. **Filtros:** nível, modalidade, contrato e data de publicação.
5. **Fit** (`scoring/`): nota de 0 a 100, com a explicação de cada critério.
6. **Telas** (`web/`): páginas locais servidas em Flask.

O motivo das principais escolhas, e o que cada uma custa, está em [docs/DECISOES.md](docs/DECISOES.md).

### Estrutura e arquitetura do projeto

<details>
<summary><strong>Ver as pastas do projeto</strong></summary>

```text
vagaxcore/
├── src/vagaxcore/
│   ├── cli.py           # CLI vagaxcore / vxcore: init, doctor, run, serve, update e schedule
│   ├── pipeline.py      # Orquestração: coleta, posting_guard, dedup, filtros, Fit e saída
│   ├── core/            # Config, cache, filelock, posting_guard, frescor, saúde, plugins e agendador
│   ├── sources/         # Coletores públicos sem login, BYOK linkedin_posts, modalidade e employer_page
│   ├── scoring/         # Motor de Fit 0 a 100 por nível, scorer.py, optional_terms.py e semantic.py
│   ├── onboarding/      # Leitura local de CV (.pdf/.docx/.txt/.md) e assistente vxcore init
│   └── web/             # Servidor Flask endurecido, CSS/JS, fontes .woff2 locais e templates das 5 telas
├── packs/
│   ├── tech-br.yml      # Pack curado PT/EN de Tecnologia e Cibersegurança
│   └── design-br.yml    # Pack curado PT/EN de Design (UX/UI, Gráfico, Branding, Motion, Research)
├── examples/            # Personas fictícias: tech-junior, tech-estagio, tech-seguranca e design-ux-ui
├── docs/                # Guias ATS.md, VAGAS_ABUSIVAS.md, VAGAS_POR_AREA.md, DESIGN.md, SCHEMAS.md, SOURCES_NOTES.md, TERMOS_DO_SITE.md, ícones e capturas
├── tests/               # Suíte pytest: motor, segurança, fontes, setup e plugins
├── windows/             # Iniciador nativo (VagaXcore.exe) e instalador Inno Setup (VagaXcore-Setup.exe)
├── iniciar-windows.bat  # Atalho de duplo clique para quem baixou o .zip no Windows
├── iniciar-mac.command  # Atalho de duplo clique para macOS
├── iniciar-linux.sh     # Início rápido no Linux (o iniciar-mac.command também usa)
├── site/                # Página de download (publicada com cloudflare/ e wrangler.jsonc)
├── Dockerfile           # Imagem isolada opcional (non-root, read_only)
├── docker-compose.yml   # Execução local via container em 127.0.0.1:7433
└── data/                # Criada em execução (ignorada pelo Git): perfil, vagas e candidaturas
```

</details>

### Composição transparente do Fit (0 a 100)

O **Fit** avalia a **vaga para o candidato** com base no que está registrado em `data/candidate_profile.yml`, sem bônus opacos e sem alegar simular algoritmos fechados de ATS. O cálculo segue regras fixas: a mesma vaga com o mesmo perfil recebe sempre a mesma nota. O módulo `semantic.py` só procura conceitos cadastrados no seu perfil para não descartar uma vaga relevante, e não altera o Fit.

O Fit compara o texto do seu currículo com o da vaga. Nota baixa não diz que você é um mau profissional: às vezes falta escrever algo que você já faz, e às vezes é a vaga que pede demais.

<img src="site/fit/og.png" width="720" alt="Exemplo do Fit de uma vaga de Analista de Dados Júnior: requisitos 30 de 45, área 20 de 20, localização 8 de 20 e nível 15 de 15, total 73 de 100">

[Veja a conta deste exemplo, passo a passo](https://vagaxcore.thales-salata.dev/fit/#exemplo).

<details>
<summary><strong>Ver os quatro critérios e seus pesos</strong></summary>

| Dimensão | Peso | O que avalia |
| --- | --- | --- |
| **Requisitos** | 0 a 45 | Proporção dos termos técnicos reconhecidos na vaga que estão no seu perfil (com suavização para anúncios curtos). Hoje esta parte só compara termos. Ela não vê se a vaga pede noções ou domínio, nem onde você usou cada coisa. A versão 1.1.0 vai mudar isso. O que o anúncio marca como diferencial ou desejável vale metade de um requisito; na dúvida, conta como requisito. |
| **Área / Trilha** | 0 a 20 | Correspondência entre título/escopo e cargos-alvo (títulos `fullstack` explícitos têm prioridade; flexões de gênero em português são normalizadas). |
| **Localização** | 0 a 20 | Aderência geográfica configurada por cidade/região metropolitana, estado, trabalho remoto ou fora da região. |
| **Nível / Senioridade** | 0 a 15 | Alinhamento com os níveis selecionados (`estágio`, `trainee`, `júnior`, `pleno` e/ou `sênior`), dando 15/15 a qualquer nível marcado nas preferências. |

</details>

Você também pode restringir **modalidade preferida** (`remoto`, `híbrido`, `presencial` ou `tanto faz`) e **tipo de contrato** (`estágio`, `trainee`, `CLT`, `PJ` ou `tanto faz`). Anúncios que omitem esses campos continuam visíveis para evitar falsos negativos.

### Fontes públicas, modos de senioridade e Pack Tech Brasil

<details>
<summary><strong>Ver fontes, personas de teste e packs</strong></summary>

- **Fontes públicas sem login:** o app usa o canal oficial para candidatos quando ele existe e atende à coleta, como na Sólides, e páginas ou rotas públicas nas demais. São elas: API do portal Gupy (o [MCP oficial da Gupy](https://candidatos.gupy.io/ia-para-pessoas-candidatas) é para assistentes de IA, e o app não o usa), [MCP público oficial de candidatos da Sólides](https://solides.com.br/lp/mcp-solides-vagas/), Quickin (sitemap incremental e JSON-LD), LinkedIn público (guest), Catho, Indeed BR e Glassdoor (via [`python-jobspy`](https://github.com/speedyapply/JobSpy)), ProgramaThor, Trampos.co e MeuHome. Detalhes e limitações ficam em [docs/SOURCES_NOTES.md](docs/SOURCES_NOTES.md).
- **Enriquecimento com cache:** `fetch_detail()` busca detalhes completos em Gupy, Sólides, Catho, LinkedIn público, MeuHome e ProgramaThor (apenas domínios permitidos, limite padrão de `120` detalhes por coleta e parada segura em 429/999) e reutiliza cache persistente em `data/cache/job_details_cache.json`. Quando uma fonte ainda não retorna o texto completo, a tela **Vagas** oferece link direto **Ler no site ↗**.
- **`+ Analisar vaga avulsa` (vagas externas):** nas telas **Hoje** e **Vagas**, cole qualquer vaga recebida por WhatsApp, indicação ou LinkedIn para ver na hora o Fit (0 a 100), termos cobertos, gaps, `scope_alerts` e selos neutros, com opção de salvar em `data/manual_jobs.json` e no Kanban. Para tirar uma vaga avulsa da lista, use **Excluir** na tela **Vagas**.
- **Descoberta opcional BYOK (`.env`):** publicações públicas no LinkedIn (`linkedin_posts`) usando sua própria chave Tavily, Serper ou Brave.
- **4 personas fictícias prontas para teste:**
  - **Formado / Júnior** (`examples/tech-junior/`): backend/fullstack júnior em São Paulo.
  - **Estágio** (`examples/tech-estagio/`): `only_internships: true`, curva invertida e varredura `vacancy_type_internship` na Gupy.
  - **Segurança da Informação / Cibersegurança** (`examples/tech-seguranca/`): roteamento automático para `query_tiers: ["security"]` cobrindo SOC/Blue Team, CSIRT, AppSec, DevSecOps, Pentest/Red Team, Cloud Security, Vulnerabilidades, IAM, GRC e Segurança de Redes.
  - **Design UX/UI & Gráfico** (`examples/design-ux-ui/`): usando `packs/design-br.yml` (Belo Horizonte / Remoto), cobrindo UX/UI, Product Design, Gráfico/Visual, Branding, Motion/3D, Social Media e UX Research.
- **Packs disponíveis (`packs/`):**
  - **`tech-br.yml`:** mais de 500 habilidades (550+ contando certificações) em 8 trilhas Tech e Cibersegurança, incluindo AWS/Azure/GCP/Oracle, IA e Agentes de IA (MCP, RAG, LLMs, bancos vetoriais), Pacote Office/Excel/Power Platform, frameworks e documentação, além de `ambiguous_terms`, `scope_alerts` (suporte geral, comercial/social media, rotinas administrativas/SAC) e selos neutros (**`Plantão / Escala`**, **`Possui teste técnico`**, **`Exige CNH / Viagens`**).
  - **`design-br.yml`:** sinônimos PT/EN para 6 trilhas de Design (Figma, Adobe Creative Cloud, Design Systems, Branding, Motion, Research), `meuhome.areas: ["Design"]`, `programathor` desativado por padrão, exclusões contra falsos positivos (sobrancelhas, unhas, cílios, interiores, moda), alertas de desvio/acúmulo de função (`scope_alerts` para Social Media/métricas, copy/roteiro e vídeo/captação) e selo neutro **`Pede portfólio`** sem penalizar o Fit.
  - **Alertas de vagas abusivas (ambos os pacotes):** júnior ou estágio pedindo experiência, **Várias especialidades numa vaga só** (frentes de pessoas ou times diferentes nos requisitos obrigatórios, como Pentest, DevOps, design e frontend), selo neutro **Vaga ampla** e salário com regime no cartão, sem mudar o Fit. As definições de nível, as regras e a calibragem estão em [`docs/ALERTAS.md`](docs/ALERTAS.md).

</details>

### Personalize ou faça um fork

Você pode adaptar o VagaXcore livremente:

- **No uso local:** edite pela tela **Configurar** ou direto em `data/config.yml` e `data/candidate_profile.yml`.
- **Para mudar regras de busca, filtros ou levar para outra profissão:** faça um **Fork** no GitHub ou crie um plugin/pack usando os pontos de extensão oficiais (`entry_points` e hooks documentados em [docs/SCHEMAS.md](docs/SCHEMAS.md)).
- Pull Requests com melhorias úteis para outras pessoas são bem-vindos (veja [CONTRIBUTING.md](CONTRIBUTING.md)).

### Licença

Copyright © 2026 Thales Sgarbi Salata.

O VagaXcore é software livre sob a [AGPL-3.0](LICENSE) (`AGPL-3.0-only`), sem garantia:

- **Usar é livre**, em casa ou no trabalho, sem nenhuma obrigação. Modificar para uso próprio também.
- **Quem distribui** o programa, modificado ou não, oferece o código-fonte sob a mesma licença. Vender é permitido, esconder o código não.
- **Quem oferece uma versão modificada pela internet** dá acesso ao código dela a quem usa.
- **O nome e o logo** não vão junto: uma versão modificada usa os seus próprios ([TRADEMARK.md](TRADEMARK.md)).

Até a versão 1.0.1, e no código publicado antes desta mudança, vale a [licença MIT](LICENSES/MIT.txt). Quem recebeu essas versões continua com os direitos que ela dá.

### Uso opcional com agentes de IA

O VagaXcore roda de forma independente no terminal e no navegador. Ao usar assistentes de código como Claude Code, Codex ou Antigravity no seu clone local, [AGENTS.md](AGENTS.md) e [CLAUDE.md](CLAUDE.md) orientam a trabalhar apenas com evidências reais em `data/candidate_profile.yml`, sem inventar competências e sem expor `data/` ou `.env`.

### Segurança e privacidade

<details>
<summary><strong>Ver as proteções em detalhe</strong></summary>

- **Local por padrão:** escuta apenas em `127.0.0.1:7433` (zero exposição na rede).
- **Cabeçalhos endurecidos:** `X-Robots-Tag: noindex`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, CSP que só executa os scripts do próprio app (`script-src 'self'` com *nonce* por resposta) e `Cache-Control: no-store` nas rotas `/api/`.
- **Higienização de anúncios (`posting_guard`):** remove HTML oculto, comentários, caracteres Unicode invisíveis de ofuscação e diretivas explícitas de *prompt injection* antes da pontuação e exibição.
- **Proteção XSS, upload e SSRF:** links restritos a `http://`/`https://`, escape HTML antes do destaque de termos, upload de currículo mapeado para nomes fixos em diretório temporário (5 MB máx.) e resolução opcional `--resolve-employer` bloqueando hosts e faixas de IP internos/reservados.
- **Acesso remoto privado e CSRF:** suporte a [Tailscale Serve](https://tailscale.com/kb/1312/serve) com cookie HMAC, limite de tentativas e checagem de `Origin` / `Sec-Fetch-Site`.
- **Persistência confiável:** escrita atômica em UTF-8 e locks multiplataforma via [`filelock`](https://py-filelock.readthedocs.io/en/latest/).

</details>

- **Assinatura de código:** o `VagaXcore.exe` e o instalador do Windows ainda não têm assinatura de código (Authenticode), então o SmartScreen pode avisar antes da primeira execução. Assinar esses arquivos é um passo futuro: o programa gratuito da SignPath para código aberto avalia a reputação do projeto e não aceitou o VagaXcore por enquanto, porque ele é novo e ainda pouco conhecido. Você pode [ajudar a mudar isso](#como-ajudar). A partir da 1.0.0, o atualizador só instala versões assinadas com a chave minisign do autor, que fica fora do GitHub. O SHA-256 sozinho detecta um download corrompido, mas não uma versão publicada por quem invadiu a conta. Veja os detalhes de build, privacidade e papéis em [Code signing policy](SECURITY.md#code-signing-policy).

---

## Perguntas frequentes (FAQ)

<details>
<summary><strong>O que é o VagaXcore?</strong></summary>

O VagaXcore é um agregador e triador local de vagas gratuito e de código aberto (licença AGPL-3.0). Ele coleta oportunidades públicas no Brasil, calcula um índice transparente de aderência (Fit de 0 a 100) entre cada vaga e o seu currículo e oferece um Kanban local de candidaturas, sem enviar seus dados para servidores de terceiros.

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

O VagaXcore aceita PDF com texto selecionável, Word (`.docx`), TXT e Markdown (`.md`). Não há OCR integrado: fotos, PNG/JPG e PDFs digitalizados precisam passar por OCR local e revisão antes da importação. PDFs protegidos por senha ou corrompidos são recusados preservando os dados já salvos.

</details>

<details>
<summary><strong>Posso adaptar o VagaXcore para outra profissão fora de Tecnologia?</strong></summary>

Sim. O projeto é aberto (AGPL-3.0) e desacoplado por *domain packs* (`packs/`), schemas versionados e pontos de extensão (`entry_points`). Você pode fazer um fork para adaptar filtros e sinônimos à sua área ou publicar um pack separado seguindo [docs/SCHEMAS.md](docs/SCHEMAS.md).

</details>

---

## Como ajudar

O VagaXcore é gratuito, de código aberto e mantido por uma pessoa só, com bastante tempo e dedicação. Se ele ajudou você, estes gestos também ajudam o projeto:

- **Deixe uma estrela** no [repositório](https://github.com/Taresu/vagaxcore). Leva um clique e ajuda outras pessoas a encontrarem o projeto.
- **Compartilhe** o [site](https://vagaxcore.thales-salata.dev/) com quem está procurando vaga: colegas, grupos, comunidades e redes sociais, como o [LinkedIn](https://www.linkedin.com/sharing/share-offsite/?url=https%3A%2F%2Fvagaxcore.thales-salata.dev%2F).
- **Conte o que não funcionou** ou sugira uma melhoria nas [Issues](https://github.com/Taresu/vagaxcore/issues). Não inclua currículo nem dados pessoais.
- **Contribua** com código, textos ou termos da sua área, seguindo o [CONTRIBUTING.md](CONTRIBUTING.md).

Um projeto mais conhecido também tem mais chance de conseguir a assinatura gratuita dos arquivos do Windows. As opções avaliadas estão em [SECURITY.md](SECURITY.md#options-for-signing-the-windows-files).

### Outras iniciativas para achar vagas

- **[velrino/jobs](https://github.com/velrino/jobs):** vagas de tecnologia no Brasil, na América Latina e no mundo, publicadas como Issues do GitHub, com filtros por área, nível, modalidade e região. Confira no link original se a vaga continua aberta.

Conhece outra iniciativa aberta e gratuita? Sugira nas [Issues](https://github.com/Taresu/vagaxcore/issues).

---

## Documentação de referência e créditos

- [docs/ATS.md](docs/ATS.md): o que é um ATS, estudos, meta-análises, estatísticas verificadas e plataformas reais.
- [CHANGELOG.md](CHANGELOG.md): histórico de versões (SemVer).
- [docs/ROADMAP.md](docs/ROADMAP.md): o que vem na próxima versão e o que está em estudo, também [no site](https://vagaxcore.thales-salata.dev/roadmap/).
- [docs/DESIGN.md](docs/DESIGN.md): identidade conceitual, marca, paleta de cores e diretrizes visuais.
- [docs/SCHEMAS.md](docs/SCHEMAS.md): schemas versionados (`config.yml`, `jobs.json`), plugins (`entry_points`) e hooks de extensão.
- [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md): dependências diretas, APIs/MCPs oficiais e inspirações conceituais.
- [docs/VAGAS_ABUSIVAS.md](docs/VAGAS_ABUSIVAS.md): como diferenciar uma vaga exigente, desequilibrada ou com indício de ilegalidade, com as leis brasileiras, referências de escopo e salário, e a leitura por nível em cibersegurança.
- [docs/VAGAS_POR_AREA.md](docs/VAGAS_POR_AREA.md): o que é justo pedir em cada trilha de Tech e de Design, com dados do mercado, faixas de salário em Tech e as leis que pesam mais nessas áreas.
- [docs/DECISOES.md](docs/DECISOES.md): por que o projeto foi feito assim, com o problema, a escolha e o custo de cada decisão.
- [docs/SOURCES_NOTES.md](docs/SOURCES_NOTES.md): notas técnicas públicas sobre fontes, APIs e limitações verificadas.
- [Como venho construindo o VagaXcore](https://www.tabnews.com.br/Taresu/pitch-como-construi-o-vagaxcore-um-agregador-local-open-source-de-vagas-tech): artigo no TabNews, de dezembro de 2026, sobre as decisões técnicas do projeto.
- [AGENTS.md](AGENTS.md): guia técnico para contribuidores e agentes locais.
- Licença: [AGPL-3.0](LICENSE), com regras para o [nome e o logo](TRADEMARK.md). Até a versão 1.0.1, [MIT](LICENSES/MIT.txt).
