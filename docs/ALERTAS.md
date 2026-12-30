# Alertas de vagas: nível, frentes e salário

O VagaXcore avisa quando uma vaga pede mais do que o próprio título diz. Os avisos são informativos: o Fit não muda por causa deles, com uma exceção que já existia, a vaga júnior que exige anos de experiência ou liderança de nível acima, que perde pontos de senioridade. Cobrir muitas frentes avisa, mas não tira pontos.

Este documento diz o que o app faz. O que a lei brasileira diz sobre anúncios de vaga, as referências de salário e os princípios que esses avisos seguem estão no guia [Vaga abusiva, exigente ou ilegal?](VAGAS_ABUSIVAS.md), e a leitura de cada trilha está em [Vagas de Tech e Design](VAGAS_POR_AREA.md). Os avisos descrevem o anúncio e não afirmam que a empresa cometeu ilegalidade.

## O que cada nível significa

As regras partem destas definições. As duas primeiras referências são normas; o restante é a posição do projeto, escrita por quem mantém o VagaXcore.

- **Estágio:** pela [Lei 11.788/2008, art. 1º](https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2008/lei/l11788.htm), estágio é "ato educativo escolar supervisionado". Por isso, qualquer experiência profissional prévia exigida gera o aviso **Estágio pedindo experiência**.
- **Júnior:** executa um escopo definido e aprende com alguém do lado. Exigir 2 anos ou mais, ou um escopo de 3 frentes ou mais, é pedir alguém de nível acima com título de júnior. Se a exigência é legal é outra pergunta: em vaga CLT, o empregador não pode exigir comprovação de mais de 6 meses de experiência no mesmo tipo de atividade ([CLT, art. 442-A](https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2008/lei/l11644.htm)). O aviso de nível não julga isso; o guia explica.
- **Pleno:** resolve sozinho dentro do próprio escopo.
- **Sênior:** resolve o problema que ninguém soube definir e deixa o time melhor do que encontrou.

Especialidade também tem nome. Pentest encontra falhas num escopo e prazo combinados. Red Team emula um adversário para testar se a defesa percebe ([glossário do NIST, CNSSI 4009-2022](https://csrc.nist.gov/glossary/term/red_team)). Purple Team junta os dois para melhorar a detecção. Para o VagaXcore, Pentest e Red Team são uma frente só (ofensiva), e Purple Team não soma frentes.

Posição do projeto: vaga bem escrita não é gentileza com o candidato, é o mínimo para contratar a pessoa certa. Ferramentas de IA aceleram quem já sabe o trabalho, mas não transformam uma pessoa júnior em cinco especialistas.

## Os avisos

| Aviso | Quando aparece | Muda o Fit? |
| --- | --- | --- |
| **Júnior (exige +exp.)** no nível | Vaga júnior que exige 2 anos ou mais, dois sinais de liderança, ou 3 frentes ou mais | Só por anos ou liderança (pontos de senioridade, já era assim); as frentes não mudam |
| **Estágio pedindo experiência** | Estágio que exige 1 ano ou mais de experiência, ou 3 frentes ou mais | Não |
| **Vaga ampla** (selo neutro) | Requisitos cobrem 3 frentes ou mais, sem chegar ao alerta | Não |
| **Várias especialidades numa vaga só** | Pontuação de frentes chega a 6 (7 em coordenação e liderança); em júnior e estágio, 3 frentes bastam | Não |
| **Primeira ou única pessoa de segurança** (selo neutro) | A vaga diz que você seria a primeira ou única pessoa de segurança | Não |
| **Estágio acima de 6h por dia ou 30h semanais** (selo neutro) | Estágio com jornada acima do limite comum da [Lei 11.788/2008, art. 10](https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2008/lei/l11788.htm), em horas por semana, por dia ou num horário como "das 9h às 18h". Horas de curso, almoço informado e janelas ("dentro do período das 8h às 17h") não contam. Até 40 horas valem em período sem aulas, se o projeto pedagógico previr, por isso é selo e não alerta | Não |
| **Plantão / Escala** (selo neutro) | Plantão, sobreaviso, rodízio on-call, acionamentos fora do horário, turnos ou trabalho aos finais de semana. Não conta o que a vaga nega ("não há plantão"), a operação da empresa ("monitoramos clientes 24x7") nem folga aos finais de semana | Não |
| Salário no cartão | Valor, faixa ou teto ("até") que a vaga informa, com o regime (CLT, PJ, estágio); senão, **Salário não informado** | Não |

## Como as frentes são contadas

- Cada frente é de uma área (segurança, infraestrutura, desenvolvimento, dados, QA, design, produto). Frentes da área da própria vaga valem 1 ponto, e frentes de outras áreas valem 2. Uma analista de SOC que também cuida de IAM e GRC é comum; uma que também desenvolve o frontend não é. Assim, Pentest + DevOps + design + frontend soma 7 e alerta, e SOC + GRC + IAM soma 3 e só ganha o selo neutro.
- A área da vaga vem primeiro do título: "Analista de Segurança" que lista Kubernetes e Terraform continua sendo de segurança. Se o título nomeia duas áreas ("Coordenação de Infraestrutura e Segurança"), as duas valem 1 ponto, porque a vaga avisa o que é.
- Atacar e defender na mesma vaga, fora de Purple Team, soma 1 ponto a mais. Em coordenação não soma, porque quem coordena lidera os dois lados.
- Só contam o título e o que a vaga exige. O que ela chama de diferencial, desejável ou bônus não conta.
- Não contam as partes sobre a empresa, o time, a stack do projeto, os benefícios e o processo seletivo.
- Não conta quem trabalha junto: "acompanhar a correção junto com back end, front end, QA e DevOps" fala do time, não do trabalho da vaga. Também não conta o que a pessoa vai estudar ou tem interesse em aprender.
- O que a vaga nega não conta: "não é necessário conhecimento em React", "não há plantão", "sem CNH". "Não só" e "não apenas" não são negação.
- Palavras que só parecem uma frente não contam: *design patterns*, *security by design*, *cultura DevOps*, *Azure DevOps* (ferramenta), *ciclo de desenvolvimento de software*, *SOC 2* (é auditoria, não centro de operações).
- Algumas palavras dependem da área. "Resposta a incidentes" é trabalho de SOC numa vaga de segurança e queda de sistema numa vaga de SRE; IAM é parte de cuidar da nuvem numa vaga de infraestrutura. Numa vaga de segurança, "segurança para containers e infraestrutura como código" é trabalho de segurança, não de DevOps.
- Cargos híbridos que o mercado conhece contam como uma frente: DevSecOps, Cloud Security, AppSec, SOC e CSIRT, SRE e DevOps, MLOps, engenharia de dados, automação de testes, Purple Team. Uma vaga de auditoria, riscos ou compliance avalia todas as frentes da própria área, o que também é um trabalho só. Banco de talentos lista todos os perfis que procura e não recebe alerta de frentes.
- Uma vaga que se declara generalista ("first security hire", "única pessoa de segurança") recebe só o selo **Vaga ampla**: a amplitude é o próprio trabalho. O selo de pessoa única lembra de conferir quem cobre incidentes fora do horário.
- Dados é uma frente só. Engenharia de dados, BI e ciência de dados se misturam em vagas júnior honestas, e contá-las separadas só gerou aviso errado nas vagas reais lidas. Por isso, uma vaga júnior que junta todas elas ainda não avisa.
- As frentes, as palavras e os limites ficam no pacote (`role_fronts` e `seniority_limits` em `packs/tech-br.yml` e `packs/design-br.yml`), para ajustar sem mudar código.

## Anos de experiência

Só contam anos pedidos como experiência. Não contam a idade mínima ("maior de 18 anos"), o tempo de contrato ("estagiar por no mínimo 1 ano"), a história da empresa ("50 anos de mercado") nem qualquer número acima de 15. Numa faixa, vale o mínimo: "de 1 a 3 anos" pede 1 ano.

## Desvio e acúmulo de função

Além das frentes, cada pacote tem avisos de desvio ou acúmulo (`scope_alerts`). Eles seguem as mesmas regras de leitura (título e requisitos, sem diferenciais nem a parte sobre a empresa) e descrevem o trabalho pedido, não o destino das peças nem o produto que a pessoa constrói ("módulo de faturamento", "app de edição de vídeo"). Se você escolheu várias trilhas, vale a trilha da vaga: quem marca Design Gráfico e Social Media continua sabendo que uma vaga de designer gráfico também pede gestão de redes.

- **Design:** "peças para social media" e "criativos para tráfego pago" são trabalho de design. Avisa quando a vaga pede para gerenciar as redes ou o calendário editorial, gerir tráfego ou campanhas, escrever copy e roteiro, captar ou editar vídeo e foto, ou quando o título junta dois cargos ("Designer Gráfico e Social Media"). Google Analytics e métricas avisam em design gráfico, mas não em UX e produto, onde são parte do trabalho. Tratar fotos é design; fotografar não é. Animar a partir do roteiro de outra pessoa não é escrever roteiro, e roteiro de teste de usabilidade ou de entrevista é pesquisa. Também avisa quando a vaga pede para programar ou montar sites, menos em vaga de web designer; conhecer HTML e CSS não avisa.
- **Tech:** avisa quando a vaga pede suporte presencial ou manutenção de hardware, vendas e redes sociais, rotinas administrativas e SAC, ou quando pede para criar a marca ou os layouts ou conduzir pesquisa com usuários. Implementar o layout de outra pessoa é trabalho de frontend. Uma vaga de suporte ou help desk não é desvio para suporte; uma analista de dados que estuda faturamento ou resultados de Google Ads está fazendo análise de dados; e só avisa quem tem título de tech, para não acusar desvio numa vaga administrativa.
- **Nas duas:** avisa **Teste sem pagamento** quando a mesma frase junta um teste, desafio ou trabalho para um cliente com "sem remuneração" ou "não remunerado". Este aviso lê a vaga inteira, porque as etapas da seleção costumam ficar fora dos requisitos. Um teste técnico comum recebe só o selo que já existia.

## Calibragem

Aviso demais vira ruído, e aviso de menos esconde o problema. Os limites foram medidos de dois jeitos.

**Vagas reais.** Em 28 dez 2026, 1.342 vagas públicas diferentes da Gupy e da Sólides, coletadas sem login e sem candidatura com os quatro perfis de exemplo. Como uma vaga pode aparecer em mais de um perfil, foram 1.731 leituras: 230 no perfil de segurança, 743 no de júnior em tech, 547 no de estágio e 211 no de design (contando as que os filtros do app descartariam). Cada alerta foi lido à mão, e as vagas sem alerta foram varridas em busca de acúmulo que escapou.

| Área | Antes da auditoria | Depois da primeira rodada | O que estava errado |
| --- | --- | --- | --- |
| Segurança (230) | 15 (7%) | 1 | 13 dos 15 eram o time citado como trabalho, DevSecOps, auditoria ou banco de talentos |
| Júnior Tech (743) | 39 (5%) | 1 | faturamento e Google Ads de analista de dados, "suporte aos usuários" do sistema, "1 a 3 anos" lido como 3 |
| Estágio (547) | 53 (10%) | 1 | 14 avisos de experiência eram idade, tempo de contrato ou anos de mercado da empresa |
| Design (211) | 44 (21%) | 30 (14%) | 3 de cada 4 avisos de social media eram o destino das peças |

Nas vagas que os filtros do app deixam passar, segurança e júnior tech ficaram sem alertas e com o selo **Vaga ampla** em 14% e 5% delas; em design, 14% das vagas têm algum aviso. A varredura não achou júnior ou estágio inflados que tenham escapado: nessas amostras, "experiência prévia" em estágio aparece só como diferencial.

Esses números de "depois" mostram as regras nas mesmas vagas usadas para corrigi-las. Por isso elas foram medidas também em vagas que nunca viram.

**Medição 1, em vagas novas, antes da segunda rodada de correções.** Com as regras congeladas, 1.743 vagas que não estavam na auditoria. Cada alerta foi lido, e 30 vagas sem alerta por área foram sorteadas e lidas:

| Área | Vagas | Alertas certos | Alertas errados | Escaparam (das lidas sem alerta) |
| --- | --- | --- | --- | --- |
| Tech (dev, dados, QA, infra, suporte) | 991 | 1 | 11 | 0 de 30 |
| Segurança | 415 (cerca de 46 de segurança de fato) | 0 | 3 | 0 de 30 |
| Estágio | 77 (quase nenhum de tech) | 0 | 4 | 0 de 25 |
| Design | 260 | 24 (mais 2 duvidosos) | 27 | 2 de 30 |

Os erros viraram regras gerais, sem ajuste vaga a vaga: chamados abertos com fornecedor, "automação de rotinas administrativas" de infraestrutura, PJ com emissão de nota fiscal, DevOps que cuida do SAST, nome do curso lido como frente, certificações, descrição da empresa, "1 ano disponível para estágio", designer instrucional, editor de vídeo, "redação" como o time, lojas de shopping com "Design" no nome. Entraram também dois sinais que escaparam: produção de fotografias e "captações mobile".

**Medição 2, numa terceira amostra que não foi usada para corrigir.** Regras congeladas depois da segunda rodada, contando só as vagas que são da área pelo título (a busca por "segurança" traz muita vaga de segurança do trabalho, por exemplo). Onde nada escapou, o teto vem da regra de três: com 0 em n vagas lidas, a taxa real de casos perdidos fica abaixo de 3/n com 95% de confiança.

| Área | Vagas da área | Alertas certos | Alertas errados | Escaparam |
| --- | --- | --- | --- | --- |
| Tech | cerca de 150 | 3 | 1 | 0 de 48 lidas (até 6%) |
| Estágio em tech | 55 | nenhum alerta | | 0 de 55 lidas (até 5%) |
| Segurança da informação | 38 | nenhum alerta | | 0 de 38 lidas (até 8%) |
| Design | 15 | 1 | 0 | 1 de 14 lidas |

O alerta errado em tech era um trainee que pedia "formação concluída há, no mínimo, 1 ano", lida como experiência. Ele foi corrigido depois da medição, então esses números são de antes dessa correção. Em segurança e design a amostra é pequena demais para dar uma taxa de acerto: a Gupy e a Sólides tinham poucas vagas novas dessas áreas, e a de design que escapou pedia edição de vídeo em espanhol, idioma que os sinais ainda não cobrem.

**Selos de jornada e suporte (terceira rodada).** Os exemplos do guia [Vaga abusiva, exigente ou ilegal?](VAGAS_ABUSIVAS.md) trouxeram a negação, o 24x7 da empresa, a folga aos finais de semana, o rodízio on-call, o suporte descrito por tarefas e a jornada de estágio. Nas 4.359 leituras das três amostras, as regras novas deram 31 selos de jornada de estágio, 6 selos de plantão a mais e 1 aviso de suporte. Todos foram lidos à mão; 4 selos de jornada errados (almoço informado, janela de horário) viraram regra antes da contagem final, e nenhum aviso antigo se perdeu.

**Tarefas descritas por verbos (quarta rodada).** Os sinais novos (teste sem pagamento, design em vaga de tech, desenvolvimento em vaga de design, produto e gestão ágil) foram comparados antes e depois em 1.504 vagas reais com descrição completa no perfil de tech e em 209 delas no de design, em 30 dez 2026. Nenhum aviso apareceu ou sumiu, e nenhum Fit mudou. Ou seja, eles não geraram ruído, mas essa amostra também não traz um caso real que comprove o ganho: por enquanto, só a bateria fictícia mostra o que eles pegam.

**Bateria fictícia.** `tests/fixtures/job_alert_battery.yml` tem 128 vagas de 7 áreas, com casos que devem alertar, casos honestos que não devem e, desde a auditoria, os padrões que enganavam o app nas vagas reais, todos reescritos sem empresa, link ou contato. Com alerta em 6 pontos não há erro; em 4 ou 5, vagas honestas alertam; em 7 ou 8, vagas infladas passam.

Para medir nas vagas que você já coletou:

```bash
uv run python scripts/calibrate_role_fronts.py --data-dir data
```

O script mostra, por trilha, quantas vagas alertariam com 5, 6 e 7 pontos e lista algumas para você ler e julgar. Nada sai do seu computador.
