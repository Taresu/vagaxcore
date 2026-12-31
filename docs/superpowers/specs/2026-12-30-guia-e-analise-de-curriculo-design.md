# Guia e análise de currículo, sem nota

Desenho aprovado em 30/12/2026. Item da [Issue #71](https://github.com/Taresu/vagaxcore/issues/71), previsto para a 1.1.0.

## Intenção

Ajudar quem procura vaga a ver o que atrapalha a leitura do próprio currículo e o que ainda dá para mostrar melhor, com o motivo e a fonte de cada aviso. A pessoa decide o que mudar.

## Objetivos

- Uma página de guia, útil mesmo sem enviar arquivo.
- Avisos que mostram o trecho encontrado, não um julgamento geral.
- A mesma regra e a mesma fonte no guia e na verificação.

## O que não fazer

- Nota, percentual, contador do tipo "7/9 ok", selo "Pronto para envio" ou promessa de passar em ATS.
- Reescrever o currículo, inventar número ou estimar chance de sucesso.
- Usar modelo de IA, abrir os links do currículo ou enviar qualquer conteúdo para fora do computador.
- Dizer que CPF ou estado civil são "dados sensíveis" pela LGPD. O motivo do aviso é privacidade.

## Abordagens consideradas

| Abordagem | Vantagem | Custo |
| --- | --- | --- |
| Só o guia | Rápida | Não olha o currículo da pessoa |
| Catálogo recebido, com nota e bloqueios | Cobre mais regras | Alarmes falsos, exige IA e contraria o `AGENTS.md` |
| **Escolhida:** guia e ampliação da verificação atual | Aproveita `audit_cv_readability` e continua local | Exige medir alarmes falsos antes de lançar |

## Como fica

### Página `/guia-curriculo`

Link em `/configurar`, ao lado do envio do currículo. Não entra na navegação principal. Quatro partes: o que incluir, o que tirar, como mostrar resultados e o que conferir antes de enviar.

### Resultado da verificação

    Li 4 experiências, 12 habilidades e 2 formações. Está certo?   [Sim] [Corrigir]

    CORRIGIR
      E-mail só no cabeçalho do arquivo
      Encontrado: "ana@exemplo.com"
      Por quê: a Greenhouse informa que pode não ler contato no cabeçalho. [fonte]

    VALE REVISAR
      Frase que não diz o que foi feito
      Encontrado: "Responsável por atividades diversas"
      O que você fez, e o que mudou?

    CONFIRA VOCÊ
      Os links abrem? Datas e cargos batem com o LinkedIn?

- **Corrigir:** problema de leitura confirmado no arquivo.
- **Vale revisar:** indício que pode ter bom motivo. O texto nunca afirma erro.
- **Confira você:** o programa não consegue verificar.

### Regras

| Regra | Estado | Observação |
| --- | --- | --- |
| Pouco texto extraído | Vale revisar | Já existe. É um indício: o currículo pode ser curto mesmo. Arquivo sem nenhum texto já é recusado antes |
| Contato só no cabeçalho, no rodapé ou em caixa de texto do `.docx` | Corrigir | Ler também `word/header*.xml` e `word/footer*.xml`, com o limite de tamanho e a recusa de DOCTYPE atuais |
| Falta e-mail ou telefone | Corrigir | LinkedIn e portfólio ausentes ficam em "Vale revisar" |
| Tabelas, caixas de texto ou possíveis colunas | Vale revisar | Já existe. A detecção de colunas no PDF é aproximada |
| Arquivo acima de 2,5 MB | Vale revisar | Limite da Greenhouse, citado como tal. O envio aceita até 5 MB |
| Seções não reconhecidas | Vale revisar | Já existe |
| CPF, RG, CEP, nascimento ou estado civil | Vale revisar | Exigir o valor ou um rótulo seguido de valor. A palavra sozinha não conta. Aceitar feminino e masculino. CNH não gera aviso |
| Texto oculto | Vale revisar | `.docx`: `w:vanish`, letra minúscula ou cor branca sem fundo. PDF: letra minúscula. Texto invisível de OCR e branco sobre fundo escuro são legítimos |
| Nível de habilidade em porcentagem ou símbolos | Vale revisar | Só na seção de habilidades ou logo após o nome de uma. "Reduzi em 40%" não conta |
| Frases vagas e clichês | Vale revisar | "Dinâmico" só quando descreve a pessoa |
| Experiência só com o cargo ou sem resultado | Vale revisar | Por experiência. Resultado não precisa ter número |
| Habilidade listada sem aparecer em experiência ou projeto | Vale revisar | |
| Período faltando ou datas em formatos misturados | Vale revisar | Não julgar pausas nem tempo em cada emprego |
| Ortografia, links, extensão e aderência à vaga | Confira você | Extensão sem regra fixa de páginas: as fontes se contradizem |

As regras por experiência só rodam depois que a pessoa confirma a leitura. Se as experiências não puderem ser separadas, a tela diz isso e não mostra esses avisos.

### Catálogo

Um arquivo YAML em `src/vagaxcore/onboarding/`, lido pelo guia e pela verificação. Cada regra tem `id`, `estado`, `título`, `motivo`, `ação`, `fonte` (URL e data de leitura) e `evidência`: `estudo`, `documentação oficial`, `recomendação` ou `sugestão nossa`. As expressões de busca ficam em Python, com teste. Um teste em pytest garante campos preenchidos e `id` único, sem dependência nova.

### Dados

O arquivo continua em pasta temporária e é apagado depois da leitura. O resultado fica só na tela e some com "Apagar análise". Trechos do currículo não vão para logs. "Conferir de novo" compara com o resultado que está na tela.

## Fontes

| Fonte | Uso | Situação em 30/12/2026 |
| --- | --- | --- |
| [Greenhouse, falha na leitura](https://support.greenhouse.io/hc/en-us/articles/200989175-Unsuccessful-resume-parse) | Formatação, contato e tamanho | Página lida |
| [Harvard, guia de currículo](https://careerservices.fas.harvard.edu/resources/create-a-strong-resume/) | Linguagem, resultados e dados pessoais | Seção de dicas lida |
| [Sterkens et al., PLoS ONE, 2023](https://doi.org/10.1371/journal.pone.0283280) | Ortografia | Trechos conferidos. Ler inteiro antes de citar |
| [Zhang et al., 2026](https://arxiv.org/abs/2605.28999) | Texto oculto | Trechos conferidos no arXiv. Ler inteira a versão da USENIX antes de citar |
| [ResumeGo, 2018](https://www.resumego.net/research/one-or-two-page-resumes/) | Mostrar que a regra de uma página é discutível | Pesquisa de empresa: só em `docs/ATS.md`, na tabela separada |
| Ladders (7,4 segundos) | Nenhum | Não verificado: acesso bloqueado |

Regra sem fonte lida aparece como "sugestão nossa".

## Testes

- **Não podem gerar aviso:** "Validação de CPF e CNPJ em API", "CNH categoria B", "Administrei 12 nós de Kubernetes", "App Meu INSS", "Site dinâmico em React", "Projetei o system prompt de um chatbot" e "Reduzi o tempo de deploy em 40%".
- **Precisam gerar aviso:** "Python: 80%", "Solteira, 28 anos", CPF com e sem pontuação e e-mail só no cabeçalho do `.docx`.
- Currículos fictícios de todas as áreas dos dois pacotes, em `.pdf` e `.docx`, com a contagem de alarmes falsos registrada antes de lançar.
- Nenhum acesso à rede durante a verificação.
- Página e resultado conferidos por teclado, no celular e nos temas claro e escuro.

## Ordem de entrega

1. Catálogo, guia e os três estados, com as cinco verificações atuais.
2. Contato no cabeçalho, dados pessoais, tamanho, texto oculto e nível de habilidade.
3. Confirmação da leitura e regras por experiência.
4. Comparação com uma vaga escolhida, separando "sei, mas não escrevi" de "ainda não sei". Precisa de desenho próprio.

## Decisões de quem implementa

Nomes internos, layout dentro do visual atual e o limite de "letra minúscula", desde que medido nos currículos fictícios.
