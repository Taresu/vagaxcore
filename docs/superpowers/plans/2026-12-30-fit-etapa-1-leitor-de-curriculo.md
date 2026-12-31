# Novo Fit, etapa 1: leitor único de currículo (`ParsedCV`)

**Objetivo:** ler onde, quando e como cada habilidade aparece no currículo. Nesta etapa, o Fit e as telas não mudam.
**Desenho aprovado:** `docs/superpowers/specs/2026-12-30-fit-baseado-no-curriculo-design.md`, branch `feat/fit-curriculo`.
**Regras:** `pypdf` atual, nenhuma dependência nova, nada sai do computador, nenhum trecho do currículo em logs.

## Tarefas (teste primeiro, um commit por tarefa)

1. **Travar o comportamento atual.** Registrar em teste o resultado de hoje para os currículos de `examples/` e para PDF e DOCX fictícios. Ele precisa continuar idêntico até o fim da etapa.
2. **Camada do arquivo.** Criar `src/vagaxcore/onboarding/parsed_cv.py` com `ParsedCV`, `CvFile`, `CvEntry` e `SkillMention`.
   - `read_cv(path) -> ParsedCV` guarda formato, tamanho, texto por página, tabelas, caixas de texto, cabeçalho e rodapé do DOCX.
   - Mantém os limites atuais: 40 páginas, 200 mil caracteres, 10 MB por XML, recusa de DOCTYPE e de PDF com senha.
3. **Seções.** Reconhecer Experiência, Projetos, Habilidades, Formação e Certificações, em português e inglês. Sem título reconhecido, a seção fica vazia, sem palpite.
4. **Cargos e datas.** Ler "jan/2024", "01/2024", só o ano e "atual", com a data antes, depois ou em outra linha. `months_in(entries, today)` não soma em dobro períodos sobrepostos.
5. **Habilidades com contexto.** `skill_mentions(cv, pack)` usa o `SkillMatcher` atual e liga cada habilidade a seção, cargo, período, nível declarado e trecho de até 180 caracteres.
6. **Ligar ao app.** `extract_cv_text`, `inspect_cv_file` e `inspect_cv_across_packs` passam a usar `read_cv`. Os testes da tarefa 1 continuam iguais.
7. **Medir.** Currículos fictícios de todas as áreas dos dois pacotes, em PDF e DOCX: acertos e erros de seção, período e habilidade, registrados no PR.

## Casos com teste próprio

- PDF em duas colunas: não atribuir a habilidade ao cargo errado; na dúvida, deixar sem cargo.
- "Projetos" dentro de um emprego não abre uma seção nova.
- Ano de formatura ou de certificado não conta como tempo de trabalho.
- Data invertida, futura ou impossível fica vazia, sem erro.
- Contato só no cabeçalho do DOCX é guardado à parte e não muda o texto atual.

## Conferência e entrega

- `ruff`, todos os testes em partes paralelas e envio de um currículo fictício em `/configurar`.
- PR em rascunho, ligado à Issue #71. O merge é seu.
- A outra sessão altera `audit_cv_readability` em `feat/guia-curriculo`. Não mexo nessa função; quem entrar depois ajusta o conflito.
- **Fica para depois:** tela de confirmação, gravação no perfil, leitura das vagas e nova conta (etapas 2 a 5).
- **Execução:** recomendo que eu faça tudo nesta sessão, porque cada tarefa depende da anterior, com uma revisão da branch inteira no fim.

## Ajustes aprovados em 30/12/2026

- DOCX: ler só `mc:Choice`, com `mc:Fallback` apenas na falta dele. Limite de 10 MB e recusa de DOCTYPE também em cabeçalhos e rodapés.
- PDF: abrir quando a senha de leitura é vazia, recusar quando é preciso senha e recusar arquivos acima de 20 MB.
- Datas: início no passado com fim no futuro conta como em andamento, até hoje. O cálculo de meses é por seção.
- "Projetos" dentro de um emprego não abre seção; um título isolado, no mesmo padrão dos outros, abre.
- Texto antes do primeiro título fica em `unscoped`, nunca em Experiência.
- Campos com texto do currículo usam `repr=False`.
- A medição separa atribuição errada de campo vazio e inclui currículos bagunçados.
