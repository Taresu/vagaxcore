# Novo Fit, etapa 2: provas do currículo e confirmação

**Objetivo:** mostrar, em **Configurar**, onde cada competência aparece no currículo e em que nível, para a pessoa confirmar ou corrigir antes de salvar.

**Desenho:** [Fit baseado no currículo](../specs/2026-12-30-fit-baseado-no-curriculo-design.md), partes "Prova por habilidade", "Nível no currículo" e "Dados e migração".

**Não muda nesta etapa:** a nota. O scorer só passa a ler as provas na etapa 4.

## Peças

- `src/vagaxcore/onboarding/cv_evidence.py`
  - `skill_evidence(cv, pack, *, today) -> list[dict]`: uma linha por competência, com `skill`, `proof`, `level`, `level_source`, `months`, `last_year`, `place`, `snippet` e `source`.
  - `clean_evidence(raw, skills) -> list[dict]`: valida o que veio da tela ou do arquivo e descarta o que não tem competência correspondente.
- `POST /api/setup/parse-cv` devolve `evidence`. `POST /api/setup` grava `cv_evidence` em `candidate_profile.yml`.
- **Configurar** ganha a lista "Onde você usou cada competência", na parte 3.

## Decisões

- `proof`: `experience`, `project` (projeto ou certificação), `listed` ou vazio. Vale a prova mais forte.
- `level`: `initial`, `practical`, `strong` ou vazio. Nível escrito vale antes do tempo. Com mais de um escrito, vale o mais alto.
- Tempo, só em experiências com datas: 24 meses ou mais é forte; 6 ou mais, prático; menos de 6, inicial. A tela diz que esses limites são nossos.
- O que a pessoa muda vira `source: person` e aparece como "você informou". Reenviar o currículo não apaga essas respostas.
- Trechos têm até 180 caracteres e só são gravados com a opção marcada. A pessoa pode desmarcar ou apagar tudo.
- Pedido sem `evidence` mantém o que já estava salvo, menos o das competências removidas.
- `vxcore init --cv` não grava provas, porque ali ninguém as confirma. O comando indica a tela.

## Conferir

- Mesma nota antes e depois de salvar as provas.
- Nenhum trecho em logs ou mensagens de erro.
- Trecho com HTML aparece como texto.
- Perfil antigo, perfil sem currículo e arquivo editado à mão abrem sem erro.
- Tela em 375 px, claro e escuro, e só com o teclado.
