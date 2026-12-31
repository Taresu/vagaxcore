# Fit baseado no currículo

Desenho para revisão. Previsto para a 1.1.0, na [Issue #71](https://github.com/Taresu/vagaxcore/issues/71). A 1.0.1 não muda.

## Intenção

O Fit deve responder a uma pergunta: **o que esta vaga pede aparece no meu currículo, e com que prova?** Preferência por área, local ou nível de cargo não pode aumentar esse número.

## O que existe hoje

- Requisitos vale 45 pontos. Área, local e nível somam 55.
- O nível atual compara a vaga com o nível que a pessoa **marcou como alvo**. Também é preferência.
- Uma vaga sem nenhum termo reconhecido recebe 22 pontos neutros e pode chegar a 77.
- "Encontrou evidência" significa apenas que o termo está na lista do perfil.
- O texto do currículo é descartado depois da leitura. Não se guarda onde cada habilidade foi usada.
- `optional_terms.py` já separa diferenciais, que valem metade. Falta tratar o que o anúncio chama de obrigatório.

Medição em 427 anúncios distintos de tecnologia, com o vocabulário do pacote: mediana de 6 termos por anúncio, 24% com menos de 3, 35% com diferenciais, 13% com obrigatório explícito e 13% com alternativas ("Java ou Kotlin"). É uma coleta local, não uma amostra do mercado.

## Objetivos

- Fit de 0 a 100 só com requisitos da vaga e provas do currículo.
- Ler o nível pedido em cada habilidade.
- Mostrar a conta requisito por requisito, com o trecho dos dois lados.
- Não dar nota quando a leitura for insuficiente.
- Um único leitor de currículo para o Fit e para a [verificação do currículo](https://github.com/Taresu/vagaxcore/issues/71).

## O que não fazer

- Simular a nota de um ATS ou estimar chance de contratação.
- Descartar vaga por falta de nota ou por erro de leitura.
- Concluir que a pessoa não sabe algo porque o currículo não mostra.
- Reduzir a nota por pausa na carreira.
- Enviar o currículo para fora do computador ou gravar trechos em logs.
- Sugerir que a pessoa acrescente ao currículo algo que não fez.

## Abordagens consideradas

| Abordagem | Vantagem | Custo |
| --- | --- | --- |
| **Escolhida:** Fit só com o currículo | O número responde a uma pergunta só | As notas mudam e deixam de ser comparáveis com as antigas |
| Requisitos com peso 70 | Mudança pequena | Vaga sem nenhum termo ainda chega a cerca de 65 |
| Pesos atuais com teto | Rápida | Continua misturando prova e preferência |

Semântica por embeddings fica fora desta versão. Um teste preliminar com cerca de 70 vagas rotuladas não mostrou ganho claro, mas usou um modelo pequeno e não permite descartar a ideia.

## Leitura da vaga

Cada requisito lido tem: habilidade, importância, nível pedido, anos pedidos, alternativas e trecho.

**Importância**

| Tipo | Quando | Peso |
| --- | --- | --- |
| Obrigatório explícito | "obrigatório", "imprescindível", "indispensável", "eliminatório" | 1, e limita o Fit se faltar |
| Requisito | Pedido sem marca de diferencial | 1 |
| Diferencial | O que `split_requirements` já reconhece | 0,5 |

**Nível pedido**

| Nível | Expressões, com plural, gênero e inglês |
| --- | --- |
| Inicial | noções, básico, introdutório, familiaridade, contato com, interesse em, basic, familiarity |
| Prático | vivência, experiência com, experiência prática, intermediário, hands-on, working knowledge, atuação com |
| Forte | sólido, domínio, avançado, proficiência, profundo, amplo, forte, expert, especialista em, strong, deep, proven |
| Não informado | "conhecimento em", "bons conhecimentos" ou nenhuma expressão |

- A expressão vale para a habilidade da mesma frase. Em "sólida em Java e noções de Docker", cada uma recebe o seu nível.
- "Experiência comprovada" e "experiência prévia" pedem prova de uso, não nível forte.
- "3 anos com Python" se liga a Python. "3 anos na área" vira um requisito próprio de experiência geral.
- "Java ou Kotlin" é um requisito só, atendido por qualquer um dos dois.
- Certificação pedida é um requisito próprio, não um nível.
- Não contam: "boas práticas", "pleno" e "sênior" no título, versão ("Java 17"), "não é necessário" e o texto sobre a empresa.
- Vale para linguagens, frameworks, ferramentas, bancos, nuvem e métodos, nos dois pacotes. Inglês e Excel continuam com o leitor próprio e entram na lista só quando a vaga os pede.

## Leitura do currículo: `ParsedCV`

Um único leitor, com duas camadas:

- **Arquivo:** formato, tamanho, texto por página, cabeçalho e rodapé, tabelas e caixas de texto. Atende à verificação do currículo.
- **Carreira:** seções (Experiência, Projetos, Habilidades, Formação, Certificações) e menções. Cada menção guarda habilidade, seção, cargo ou projeto, início, fim, nível declarado e trecho.

Fica em `src/vagaxcore/onboarding/parsed_cv.py`. `extract_cv_text`, `match_cv_against_pack` e `audit_cv_readability` passam a usá-lo, sem mudar o resultado atual na primeira etapa.

O leitor de PDF continua sendo o `pypdf`, já instalado. PyMuPDF não será adotado: usa AGPL ou licença comercial, e o projeto era MIT quando isto foi decidido.

Se cargo, seção ou data não puderem ser lidos, o campo fica vazio e a tela informa. A pessoa confirma ou corrige a leitura antes de salvar.

### Prova por habilidade

| Prova | Quando | Crédito |
| --- | --- | --- |
| Experiência | Aparece em um trabalho, estágio ou trabalho voluntário | 1,0 |
| Projeto ou certificação | Aparece em um projeto descrito ou certificado | 0,8 |
| Citada | Só na lista de habilidades | 0,4 |
| Não encontrada | Não aparece | 0 |

Vale a prova mais forte. Quem configurou o app sem enviar currículo pode marcar, em cada habilidade, "usei no trabalho", "usei em projeto" ou "estudei". A tela mostra "você informou", para não confundir com o que foi lido do arquivo.

### Nível no currículo

1. Nível declarado, quando existir.
2. Sem declaração, o tempo de uso nas experiências datadas, sem contar duas vezes períodos sobrepostos: a partir de 6 meses atende a "prático" e a partir de 24 meses, a "forte".
3. Sem declaração e sem período: "não informado".

Os limites de 6 e 24 meses são **convenção nossa**, não regra do mercado, e a tela diz isso. O tempo é do trabalho em que a habilidade aparece, portanto é aproximado.

O último ano de uso aparece na tela, mas não reduz a nota: descontar por tempo sem uso puniria quem fez uma pausa.

## A conta

    Fit = 100 × soma(peso × crédito × nível) ÷ soma(peso)

| Nível no currículo | Fator |
| --- | --- |
| Atende ao pedido, ou a vaga não pede nível | 1,0 |
| Não informado | 0,85 |
| Abaixo do pedido | 0,6 |

- **Teto:** se um obrigatório explícito não for encontrado, o Fit não passa de 70, abaixo da faixa recomendada (75).
- **Experiência geral:** "3 anos na área" compara com o tempo dos trabalhos da área escolhida. Tempo igual ou maior vale 1; menor vale a proporção; se não puder ser lido, sai da conta e aparece como não verificado.
- **Dados insuficientes:** com menos de 3 requisitos lidos, não há número. Pela medição acima, seriam cerca de 24% dos anúncios de tecnologia com texto completo.
- **Requisitos não lidos:** linhas da seção de requisitos sem nada reconhecido aparecem como "confira no anúncio". Não entram na conta.

Pesos, créditos, fatores e teto são valores iniciais. Ficam juntos em um só lugar do código e só mudam com medição.

## Área, local e nível do cargo

- Viram filtro, etiqueta e critério de ordem. Não somam pontos.
- A ordem padrão usa faixas de Fit (75 ou mais, 60 a 74, 45 a 59, abaixo de 45) e, dentro da faixa, as preferências.
- "Dados insuficientes" forma um grupo próprio, visível, depois da faixa de 60 a 74.
- `min_score` deixa de descartar vagas sem nota.
- Cargo de nível diferente do alvo recebe etiqueta, como "Sênior: acima do seu alvo", sem limitar o Fit.

## O que a pessoa vê

    Fit 45   lidos 5 requisitos, 3 linhas para conferir

    Python   obrigatório, sólido   2 experiências, 26 meses     atende
    Docker   noções                projeto                      nível não informado
    Kafka    prática               só na lista de habilidades   citada, sem prova
    AWS      avançado              não encontrada               falta no currículo
    Scala    diferencial           não encontrada               falta no currículo

    Remota · Sua área · Pleno: acima do seu alvo

Cada linha abre o trecho da vaga e o do currículo. A palavra "evidência" sai da tela, dos READMEs e do site quando significar apenas "está no perfil".

## Dados e migração

- O arquivo do currículo continua sendo apagado depois da leitura.
- As menções ficam em `data/candidate_profile.yml`, com trechos de até 180 caracteres. A tela avisa antes de salvar e permite apagar.
- Quem já usa o app, ou configurou sem currículo e não marcou como usou cada habilidade, não tem prova lida. Nesse caso as habilidades do perfil valem crédito 1 e o Fit aparece como "sem prova lida", com um convite para enviar o currículo. Tratar tudo como "citada" derrubaria todas as notas por falta de leitura, não por falta de experiência.
- Cada nota guarda `fit_version`. Notas antigas não são comparadas com as novas, inclusive em `funnel_calibration.py`.

## Avaliação

A Issue #71 só recebe "pronto" depois destas medidas:

1. **Leitura:** 60 anúncios anotados à mão, metade usada para ajustar e metade só para o teste final. Informar acertos e erros de habilidade, importância e nível.
2. **Currículos fictícios** de todas as áreas dos dois pacotes, em PDF e DOCX.
3. **Ordem:** comparar o Fit antigo e o novo por acertos entre os 10 e os 20 primeiros e por AUC, com intervalo de confiança.
4. **Vagas novas:** pelo menos 100, coletadas depois do ajuste e rotuladas antes de ver a nota.

Cada vaga recebe duas respostas: "atendo ao que ela pede?" e "eu me candidataria?". O Fit é avaliado pela primeira. A segunda inclui preferências e avalia a ordem da lista. Os rótulos ficam em `data/`, fora do Git.

Se o novo Fit não ordenar melhor que o antigo nas vagas novas, o resultado será registrado e os valores revistos antes do lançamento.

## Testes que não podem faltar

- Cargo e datas em linhas separadas, datas antes do cargo, "atual", "jan/2024", "01/2024" e só o ano.
- Dois trabalhos no mesmo período não somam tempo em dobro.
- Currículo em duas colunas e currículo sem seções reconhecidas.
- "Sólida em Java e noções de Docker", "Java ou Kotlin", "não é necessário AWS", "boas práticas", "Java 17".
- Mudar área, local ou nível-alvo não altera o Fit.
- Vaga com menos de 3 requisitos fica sem número e não é descartada.
- Obrigatório ausente limita a 70; diferencial ausente, não.
- Perfil antigo abre sem erro e mostra "sem prova lida".
- Nenhum trecho do currículo em logs.

## Ordem de entrega

1. `ParsedCV`, sem mudança de resultado, combinado com a branch da verificação do currículo.
2. Provas e níveis do currículo, com a tela de confirmação.
3. Leitura dos requisitos da vaga e medição.
4. Nova conta, filtros, ordem e migração.
5. Avaliação com vagas novas, site, READMEs e imagens.

## Decisões de quem implementa

Nomes internos, formato exato no YAML e layout dentro do visual atual.
