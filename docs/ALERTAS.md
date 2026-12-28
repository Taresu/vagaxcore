# Alertas de vagas: nível, frentes e salário

O VagaXcore avisa quando uma vaga pede mais do que o próprio título diz. Os avisos são informativos: o Fit não muda por causa deles, com uma exceção que já existia, a vaga júnior que exige experiência de nível acima, que perde pontos de senioridade.

## O que cada nível significa

As regras partem destas definições. As duas primeiras referências são normas; o restante é a posição do projeto, escrita por quem mantém o VagaXcore.

- **Estágio:** pela [Lei 11.788/2008, art. 1º](https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2008/lei/l11788.htm), estágio é "ato educativo escolar supervisionado". Por isso, qualquer experiência profissional prévia exigida gera o aviso **Estágio pedindo experiência**.
- **Júnior:** executa um escopo definido e aprende com alguém do lado. Exigir 2 anos ou mais, ou um escopo de 3 frentes ou mais, é pedir alguém de nível acima com título de júnior.
- **Pleno:** resolve sozinho dentro do próprio escopo.
- **Sênior:** resolve o problema que ninguém soube definir e deixa o time melhor do que encontrou.

Especialidade também tem nome. Pentest encontra falhas num escopo e prazo combinados. Red Team emula um adversário para testar se a defesa percebe ([glossário do NIST, CNSSI 4009-2022](https://csrc.nist.gov/glossary/term/red_team)). Purple Team junta os dois para melhorar a detecção. Para o VagaXcore, Pentest e Red Team são uma frente só (ofensiva), e Purple Team não soma frentes.

Posição do projeto: vaga bem escrita não é gentileza com o candidato, é o mínimo para contratar a pessoa certa. Ferramentas de IA aceleram quem já sabe o trabalho, mas não transformam uma pessoa júnior em cinco especialistas.

## Os avisos

| Aviso | Quando aparece | Muda o Fit? |
| --- | --- | --- |
| **Júnior (exige +exp.)** no nível | Vaga júnior que exige 2 anos ou mais, dois sinais de liderança, ou 3 frentes ou mais | Sim, pontos de senioridade (já era assim) |
| **Estágio pedindo experiência** | Estágio que exige 1 ano ou mais de experiência, ou 3 frentes ou mais | Não |
| **Vaga ampla** (selo neutro) | Requisitos cobrem 3 frentes ou mais, sem chegar ao alerta | Não |
| **Várias especialidades numa vaga só** | Pontuação de frentes chega a 6 (7 em coordenação e liderança); em júnior e estágio, 3 frentes bastam | Não |
| **Primeira ou única pessoa de segurança** (selo neutro) | A vaga diz que você seria a primeira ou única pessoa de segurança | Não |
| Salário no cartão | Valor, faixa ou teto ("até") que a vaga informa, com o regime (CLT, PJ, estágio); senão, **Salário não informado** | Não |

## Como as frentes são contadas

- Cada frente é de uma área (segurança, infraestrutura, desenvolvimento, dados, QA, design). Frentes da área da própria vaga valem 1 ponto, e frentes de outras áreas valem 2. Uma analista de SOC que também cuida de IAM e GRC é comum; uma que também desenvolve o frontend não é. Assim, Pentest + DevOps + design + frontend soma 7 e alerta, e SOC + GRC + IAM soma 3 e só ganha o selo neutro.
- Só contam o título e o que a vaga exige. O que ela chama de diferencial, desejável ou bônus não conta.
- Não contam as partes sobre a empresa, o time, a stack do projeto, os benefícios e o processo seletivo.
- Palavras que só parecem uma frente não contam: *design patterns*, *security by design*, *cultura DevOps*, *ciclo de desenvolvimento de software*, *SOC 2* (é auditoria, não centro de operações). "Resposta a incidentes" conta como defesa (SOC), porque quase toda vaga de segurança pede; DFIR conta só com forense, CSIRT ou análise de malware.
- Uma vaga que se declara generalista ("first security hire", "única pessoa de segurança") recebe só o selo **Vaga ampla**: a amplitude é o próprio trabalho. O selo de pessoa única lembra de conferir quem cobre incidentes fora do horário.
- As frentes, as palavras e os limites ficam no pacote (`role_fronts` e `seniority_limits` em `packs/tech-br.yml` e `packs/design-br.yml`), para ajustar sem mudar código.

## Calibragem

Segurança é multidisciplinar, e aviso demais vira ruído. Os limites foram medidos de dois jeitos.

**Vagas reais.** Em 28 dez 2026, 590 vagas públicas da Gupy e da Sólides, coletadas com os quatro perfis de exemplo e passadas pelos filtros do app, sem login e sem candidatura:

| Perfil de exemplo | Vagas | Com alerta | Em segurança |
| --- | --- | --- | --- |
| Segurança | 107 | 8 (7%) | 7 de 86 (8%) |
| Júnior Tech | 297 | 8 (3%) | 6 de 67 (9%) |
| Estágio Tech | 136 | 1 (1%) | 0 de 2 |
| Design | 50 | 1 (2%) | não se aplica |

Contando todas as frentes com o mesmo peso e alerta em 4, 21% das vagas de segurança alertavam. O peso por área e as correções de palavras (*security by design*, *resposta a incidentes*, *ciclo de desenvolvimento*) baixaram isso para 8%, e as vagas que seguem alertando pedem de fato trabalho de várias pessoas, como uma vaga de AppSec que também pede pentest, resposta a incidentes, DevOps, frontend, backend e QA.

**Bateria fictícia.** `tests/fixtures/job_alert_battery.yml` tem 42 vagas de 7 áreas (segurança, desenvolvimento, infraestrutura, dados, QA, estágio e design), com casos que devem alertar e casos honestos que não devem. Com alerta em 6 pontos não há erro; em 4 ou 5, vagas honestas alertam; em 7 ou 8, vagas infladas passam.

Para medir nas vagas que você já coletou:

```bash
uv run python scripts/calibrate_role_fronts.py --data-dir data
```

O script mostra, por trilha, quantas vagas alertariam com 5, 6 e 7 pontos e lista algumas para você ler e julgar. Nada sai do seu computador.
