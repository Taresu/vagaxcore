# O que é um ATS? Evidências, estudos e plataformas reais

[English version](ATS.en.md) · [Voltar ao README](../README.md)

Antes de avaliar vagas ou ajustar seu currículo, vale entender o software que costuma ficar entre a sua candidatura e a pessoa recrutadora.

## 1. Definição objetiva

**ATS** é a sigla para ***Applicant Tracking System*** (em português, **Sistema de Rastreamento de Candidatos**). É o software usado por departamentos de RH e empresas de recrutamento para publicar vagas, receber inscrições, extrair texto de currículos, aplicar perguntas eliminatórias (*knockout questions*), filtrar perfis por critérios ou palavras-chave e acompanhar cada etapa do processo seletivo.

### O que é fato e o que é mito

- **Fato:** quando uma única vaga recebe centenas ou milhares de currículos, empresas dependem de ATS para transformar PDFs e formulários em um banco de dados pesquisável, aplicar filtros (como cidade, senioridade, idiomas e ferramentas) e ordenar candidaturas por aderência.
- **Fato:** currículos com texto não selecionável (PDF escaneado ou imagem), colunas complexas, tabelas aninhadas ou termos muito fora do vocabulário da vaga podem ter leitura parcial na extração automática, reduzindo sua visibilidade nas buscas internas dos recrutadores.
- **Mito comum:** nem todo ATS funciona como um "robô autônomo" que descarta sozinho todo currículo que não atinge uma nota secreta. Na prática, muitos sistemas apenas **armazenam, filtram e ordenam** candidatos para que recrutadores humanos pesquisem a base. O problema surge quando filtros rígidos, perguntas eliminatórias mal calibradas ou ranqueamentos pouco transparentes deixam bons perfis enterrados no fim da fila.

---

## 2. O que mostram estatísticas, estudos e meta-análises confiáveis

A primeira tabela traz só trabalhos **revisados por pares**, e diz se cada número foi conferido no texto completo da versão publicada. A segunda traz pesquisas de opinião feitas por empresas e trabalhos ainda sem revisão: servem de contexto, não de prova. O site e o README usam só a primeira, com uma exceção identificada: o número da Gupy sobre os 10 primeiros currículos, explicado na [seção 3](#o-que-significa-estar-no-topo).

| Fonte e tipo | Ano | Principais achados verificados | Referência |
| --- | --- | --- | --- |
| **Moritz, Pomrehn, Steinmetz & Wehner** (*Human Resource Management Review*, **meta-análise**) | 2026 | Meta-análise de **53 estudos** (**73 amostras**, **24.578 participantes** e **365 tamanhos de efeito**, publicados de 2019 a 2025) que comparam decisões por algoritmo e decisões humanas no RH, em seleção, carreira e avaliação de desempenho. Decisões por algoritmo estão associadas a percepção menor de justiça (inclusive procedimental), de equidade e de confiança, e a menor atratividade da empresa e intenção de se candidatar. Os efeitos são pequenos (correlações de 0,12 a 0,21), vêm quase todos de cenários experimentais e não apareceram entre gestores de RH. Conferido no texto completo. | [DOI: 10.1016/j.hrmr.2026.101135](https://doi.org/10.1016/j.hrmr.2026.101135) |
| **Wilson & Caliskan** (University of Washington, *AAAI/ACM AIES*, auditoria empírica) | 2024 | Com base em mais de **3 milhões de comparações currículo-vaga**, em três modelos abertos de *embeddings* de texto e 9 ocupações, **85,1%** dos testes estatísticos de viés racial favoreceram nomes associados a pessoas brancas e 8,6% favoreceram nomes associados a pessoas negras (p. 1584), com desvantagem interseccional acentuada para homens negros. Com nomes de frequência parecida no corpus de referência, o padrão se inverteu: 51,9% dos testes favoreceram nomes associados a pessoas negras e 22,2%, a pessoas brancas (p. 1585). Uma errata publicada pelas autoras no arXiv em agosto de 2026 informa que os resultados só de gênero estavam invertidos, por isso eles não aparecem aqui; os de raça e os interseccionais foram replicados. Lido por inteiro. | [DOI: 10.1609/aies.v7i1.31748](https://doi.org/10.1609/aies.v7i1.31748) |
| **Wilson, Sim, Gueorguieva & Caliskan** (University of Washington, *AAAI/ACM AIES*, 2025, experimento revisado por pares) | 2025 | **528 pessoas** escolheram currículos com e sem sugestões de uma IA simulada. Sem IA, ou com IA sem preferência racial, escolheram todos os grupos por igual. Com IA enviesada, seguiram a preferência dela em até **90%** das vezes, e mesmo quem achou a sugestão ruim ou pouco importante podia ser influenciado. Lido por inteiro. | [DOI: 10.1609/aies.v8i3.36749](https://doi.org/10.1609/aies.v8i3.36749) |
| **Wilson, Sim, Gueorguieva, Chatterjee & Caliskan** (*ACM FAccT*, reanálise do experimento de 2025) | 2026 | Reanalisa o tempo de leitura dos currículos do **mesmo experimento com 528 participantes**, não uma amostra independente. Após os filtros, analisa **6.417 observações** de currículos (pp. 5696–5697). O maior contraste relatado foi **55,6% mais tempo de leitura sem recomendações de IA do que com recomendações neutras** (razão 1,556; IC 95%: 1,425–1,70; p. 5701). A condição sem IA vinha sempre primeiro; a prática com a tarefa pode explicar parte da diferença, impedindo atribuí-la só à IA (apêndice I, pp. 5724–5725). São cenários experimentais nos Estados Unidos, não contratações reais. Versão publicada lida por inteiro. | [DOI: 10.1145/3805689.3812381](https://doi.org/10.1145/3805689.3812381) |
| **Hunkenschroer & Luetge** (*Journal of Business Ethics*, **revisão sistemática**) | 2022 | Revisão sistemática de **51 artigos**, publicados em 40 periódicos de direito, gestão, psicologia organizacional e computação (a busca incluiu também textos para profissionais), sobre a ética do uso de IA no recrutamento e na seleção. Mapeia oportunidades, riscos (viés, falta de transparência e de explicação) e formas de reduzir esses riscos. Conferido no texto completo. | [DOI: 10.1007/s10551-022-05049-6](https://doi.org/10.1007/s10551-022-05049-6) |
| **Köchling & Wehner** (*Business Research*, **revisão sistemática**) | 2020 | Reúne **36 artigos de 2014 a 2020** sobre discriminação e justiça em decisões algorítmicas no recrutamento, seleção e desenvolvimento de pessoas (p. 795; método e seleção, pp. 804–808). A maioria dos trabalhos é não empírica; a revisão não é uma meta-análise nem estima uma taxa geral de rejeição por ATS. Discute como dados históricos enviesados ou pouco representativos podem reproduzir discriminação e recomenda transparência, controle da qualidade dos dados e auditoria humana (pp. 836–840). Versão publicada lida por inteiro. | [DOI: 10.1007/s40685-020-00134-w](https://doi.org/10.1007/s40685-020-00134-w) |
| **Raghavan, Barocas, Kleinberg & Levy** (*ACM FAT\*/FAccT*, auditoria de fornecedores) | 2020 | Analisa o que **18 fornecedores** de avaliação algorítmica de candidatos divulgavam em abril de 2019. Em geral, os sites não deixavam claro se os modelos eram validados, nem como. Discute também como as técnicas para reduzir viés se relacionam com a lei antidiscriminação dos Estados Unidos. Lido por inteiro. | [arXiv:1906.09208](https://arxiv.org/abs/1906.09208) |

### Pesquisas de opinião e trabalhos sem revisão por pares

Pesquisas de empresas costumam ter conflito de interesse e método fechado. *Preprints* e *working papers* ainda não passaram por revisão. Use estes números com cuidado.

| Fonte e tipo | Ano | Principais achados verificados | Referência |
| --- | --- | --- | --- |
| **Xu, Li & Jiang** (resumos de 1 e 2 páginas revisados na *ACM EAAMO* e na *AAAI/ACM AIES*, 2025; o artigo completo, com método e tabelas, é *preprint*) | 2025 | Modelos de linguagem preferiram currículos escritos por eles mesmos. Em simulações de **24 ocupações**, quem usou o mesmo modelo do avaliador teve de **23% a 60%** mais chance de ser pré-selecionado do que pessoas igualmente qualificadas com currículo escrito por humanos. | [EAAMO](https://doi.org/10.1145/3757887.3767676), [AIES](https://doi.org/10.1609/aies.v8i3.36755), [arXiv:2509.00462](https://arxiv.org/abs/2509.00462) |
| **Harvard Business School & Accenture** (mesmo estudo da linha abaixo, dados de adoção) | 2021 | **63%** dos empregadores ouvidos nos Estados Unidos, no Reino Unido e na Alemanha usam um sistema de gestão de recrutamento (**75%** nos Estados Unidos e **69%** entre empresas com mais de 1.000 pessoas). Entre os que usam, mais de **90%** o empregam para filtrar ou ordenar candidatos. | [Harvard Business School (Item 60682)](https://www.hbs.edu/faculty/publications/60682) |
| **Harvard Business School & Accenture** (Fuller, Raman, Sage-Gavin & Hines, *Hidden Workers: Untapped Talent*) | 2021 | **88% dos empregadores** concordam que sistemas automatizados de triagem filtram candidatos qualificados em funções de alta especialização, e **94%** concordam no caso de funções de qualificação intermediária, por não coincidirem exatamente com os critérios ou palavras-chave da descrição da vaga. | [Harvard Business School (Item 60682)](https://www.hbs.edu/faculty/publications/60682) |
| **Galdin & Silbert** (dados de uma plataforma de trabalho e modelo simulado, *preprint*) | 2025 | Quando o texto da candidatura deixa de indicar a capacidade de quem escreve, os **20% mais capazes** são contratados **19% menos** e os 20% menos capazes, **14% mais**. | [arXiv:2511.08785](https://arxiv.org/abs/2511.08785) |
| **Gao, Jiang & Yan** (auditoria de 14 modelos de linguagem, *preprint*) | 2026 | Com **24.024 pares** de perfis idênticos, exceto pelo nome, por modelo, só o modelo de 2023 favoreceu nomes associados a pessoas brancas (**2,12 pontos percentuais**). Os lançados a partir de 2024 não mostraram diferença ou favoreceram nomes associados a pessoas negras (até **3,01 pontos**). Contrasta com Wilson & Caliskan: o viés depende do modelo e do método. | [arXiv:2606.28978](https://arxiv.org/abs/2606.28978) |
| **Pagan, Ebling, Ionescu & Hannák** (auditoria com cartas de apresentação, *preprint*) | 2026 | Em **414.000 avaliações**, com 11 modelos que escrevem e 9 que avaliam, a preferência pelo próprio texto foi fraca e, com a carta lida sozinha, ocorreu nos dois sentidos. O efeito maior foi a desvantagem de cartas escritas por modelos pequenos, executados localmente. Contrasta em parte com Xu, Li & Jiang. | [arXiv:2610.41866](https://arxiv.org/abs/2610.41866) |
| **Jabarian & Henkel** (agentes de voz, experimento de campo, *working paper*) | 2026 | Em cerca de **70 mil candidaturas** para atendimento ao cliente nas Filipinas, quem foi entrevistado por um agente de IA teve **12%** mais chance de receber proposta. Recrutadores humanos avaliaram as entrevistas e decidiram. | [arXiv:2607.28222](https://arxiv.org/abs/2607.28222) |
| **Aka, Palikot, Ansari & Yazdani** (entrevista com IA, dois experimentos, *preprint*) | 2026 | Em vagas júnior de tecnologia, quem foi selecionado com ajuda da entrevista por IA passou mais na entrevista humana final (**17,5 a 20 pontos percentuais**, com margem de erro grande). **75%** dos convidados não concluíram a entrevista com IA. Dois autores são ligados à plataforma micro1. | [arXiv:2507.08029](https://arxiv.org/abs/2507.08029) |
| **Greenhouse** (pesquisa de opinião de uma empresa que vende entrevistas com IA) | 2026 | Entre **1.200 pessoas** que procuram emprego nos Estados Unidos, **63%** já foram entrevistadas por uma IA, **70%** não foram avisadas com clareza antes e **38%** desistiram de um processo por causa disso. | [Greenhouse](https://www.greenhouse.com/newsroom/63-of-job-seekers-have-faced-an-ai-interview-most-havent-had-a-good-one-yet) |
| **Robert Half** (pesquisa de opinião de uma empresa de recrutamento, Brasil) | 2026 | **74%** dos responsáveis por contratação dizem que candidaturas feitas com IA aumentaram o tempo para preencher uma vaga. | [Robert Half](https://www.roberthalf.com/br/pt/sobre-robert-half/imprensa/candidaturasgeradas) |
| **Michael Page**, *Talent Trends* (pesquisa de opinião de uma empresa de recrutamento) | 2026 | **73%** dos candidatos brasileiros usam IA para adaptar o currículo e **55%** dos gestores a usam em etapas do recrutamento. Dados lidos na imprensa, não no relatório original. | [InfoMoney](https://www.infomoney.com.br/carreira/todo-mundo-usa-ia-no-curriculo-e-o-rh-ja-nao-sabe-quem-e-quem/) |

---

## 3. Plataformas que operam como ATS hoje em dia

Muitas vezes você já passou por um ATS sem perceber: basta clicar em "Candidatar-se" e notar o endereço da página mudar para o portal de recrutamento de um desses fornecedores.

### Amplamente usadas no Brasil

| Plataforma | Perfil típico de uso | Cobertura no VagaXcore |
| --- | --- | --- |
| **[Gupy](https://www.gupy.io)** | Muito presente em médias e grandes empresas no Brasil (incorporou também a antiga Kenoby). Usa formulários estruturados, etapas de testes e ordenação por aderência para o recrutador. | Coleta pública direta (API do portal, sem login). |
| **[Sólides](https://solides.com.br/)** | Popular em pequenas e médias empresas no Brasil; combina gestão de vagas com mapeamento comportamental. | Coleta pública direta via MCP oficial de candidatos (sem login). |
| **[Quickin](https://www.quickin.io/)** | Usada por consultorias de recrutamento, times enxutos e empresas de tecnologia para triagem e *hunting*. | Coleta pública incremental via sitemap e JSON-LD (sem login). |

### Muito presentes em empresas de tecnologia e vagas globais/remotas

| Plataforma | Onde costuma aparecer |
| --- | --- |
| **[Workday](https://www.workday.com)** | Grandes multinacionais e corporações da Fortune 500. |
| **[Greenhouse](https://www.greenhouse.com)** | Empresas de tecnologia em crescimento, startups e companhias globais. |
| **[Lever](https://www.lever.co)** | Times de tecnologia, produto e startups internacionais. |
| **[Ashby](https://www.ashbyhq.com)** | Startups de tecnologia e empresas *remote-first*. |
| **[SmartRecruiters](https://www.smartrecruiters.com)** | Empresas médias e grandes com operações em vários países. |
| **[iCIMS](https://www.icims.com)** | Grandes operações corporativas de alto volume (varejo, indústria, serviços). |
| **[Oracle Recruiting](https://www.oracle.com/human-capital-management/recruiting/)** (inclui legado Taleo) | Grandes corporações e grupos tradicionais. |
| **SAP SuccessFactors** | Multinacionais que operam sobre o ecossistema SAP. |

*(Nota: portais como LinkedIn, Indeed, Glassdoor, Catho, ProgramaThor, Trampos.co e MeuHome atuam primariamente como agregadores ou quadros de vagas que, com frequência, redirecionam a candidatura para um dos ATS acima.)*

### O que a Gupy diz sobre a própria ordenação

Resumo de páginas da própria Gupy, lidas em 30/12/2026. As principais são a [visão técnica](https://suporte.gupy.io/s/suporte/article/Como-a-Inteligencia-Artificial-da-Gupy-funciona-na-ordenacao-de-pessoas-candidatas-visao-tecnica?language=pt_BR), a página da [Ordenação Padrão](https://suporte.gupy.io/s/suporte/article/Como-funciona-a-Ordenacao-Padrao-das-pessoas-candidatas) e a [central de ajuda para candidatos](https://suporte-candidatos.gupy.io/s/article/Como-as-empresas-utilizam-a-nova-ordena%C3%A7%C3%A3o-de-candidaturas-da-Gupy?language=pt_BR). É a empresa descrevendo o próprio produto; não encontramos auditoria independente publicada.

- **O que faz:** ordena as candidaturas em quatro faixas de aderência (muito alta, alta, média e baixa). Segundo a Gupy, a ordenação não aprova, não reprova e não aplica nota de corte, e todas as candidaturas continuam visíveis para a empresa. As [perguntas eliminatórias](https://www.gupy.io/blog-do-emprego/como-funciona-a-ordenacao-da-gupy) que a empresa cadastra são outra coisa e podem eliminar.
- **Ordenação Padrão, [dez critérios](https://suporte.gupy.io/s/suporte/article/Como-a-Gupy-IA-ordena-as-pessoas-candidatas):** experiência, formação, cursos e certificados, habilidades, idiomas, salário, distância, indicação, candidatura interna e pré-entrevista. Quase todos dependem da vaga: habilidades e idiomas só contam se a empresa os cadastrou, salário só se há faixa e pretensão informadas, distância só em vaga presencial ou híbrida.
- **Ordenação personalizada:** a empresa escolhe os critérios e os pesos, e pode incluir fit cultural.
- **Candidatura Rápida:** tem ordenação própria, com critérios fixos.

#### Perguntas comuns

| Pergunta | O que a Gupy publica |
| --- | --- |
| **Compara com o LinkedIn?** | Não encontramos nenhuma página que diga isso. A ordenação [não considera o que não está na candidatura](https://suporte.gupy.io/s/suporte/article/Como-funciona-a-Ordenacao-Padrao-das-pessoas-candidatas). O LinkedIn aparece como origem de um [arquivo para importar](https://www.gupy.io/blog-do-emprego/preenchimento-de-curriculo). Quem recruta pode abrir o perfil por conta própria. |
| **Busca palavras-chave ou entende o sentido?** | A [visão técnica](https://suporte.gupy.io/s/suporte/article/Como-a-Inteligencia-Artificial-da-Gupy-funciona-na-ordenacao-de-pessoas-candidatas-visao-tecnica?language=pt_BR) descreve processamento de linguagem e um modelo próprio de aprendizado de máquina, sem IA generativa no cálculo. Cursos e certificados são comparados pelo nome ou pela área. |
| **Indicação conta?** | Sim, é um dos dez critérios. Pelos [termos de uso](https://www.gupy.io/termos-de-uso-recrutamento-e-selecao-candidatos), quem indicou precisa validar. |
| **Precisa comprovar as habilidades?** | Nenhuma página lida diz que a IA confere se a informação é verdadeira. Ela compara o que foi escrito. Mostrar onde você usou a habilidade ajuda a pessoa que lê. |
| **Aderência baixa quer dizer perfil ruim?** | Não necessariamente. Currículo incompleto tende a reduzir a aderência, e isso indica [menos informação, não necessariamente um perfil pior](https://suporte.gupy.io/s/suporte/article/Como-funciona-a-Ordenacao-Padrao-das-pessoas-candidatas). |

#### O que significa estar no topo

A Gupy define o topo como o perfil [mais próximo de quem a empresa, ou o mercado, historicamente contratou](https://suporte.gupy.io/s/suporte/article/Como-a-Gupy-IA-ordena-as-pessoas-candidatas) para aquele tipo de vaga. Ela mesma avisa que isso pode [reproduzir comportamentos passados de contratação](https://suporte.gupy.io/s/suporte/article/Como-funciona-a-Ordenacao-Padrao-das-pessoas-candidatas). É uma medida de semelhança, não de qualidade.

A empresa também informa que [65% das contratações acontecem entre os 10 primeiros currículos ordenados](https://www.gupy.io/blog/gaia-inteligencia-artificial-gupy). O número não vem com método nem amostra, e tem pelo menos duas leituras: a ordem acerta, ou quem recruta para de ler cedo. As duas podem valer ao mesmo tempo.

- **Falso positivo:** alguém no topo que não serve para a vaga. A empresa percebe na entrevista.
- **Falso negativo:** alguém que serviria e ficou embaixo. Se ninguém lê, ninguém percebe, e o erro não vira dado. Não encontramos taxa publicada de nenhum dos dois.

#### Onde as páginas da Gupy divergem

- **Critérios:** o [blog](https://www.gupy.io/blog-do-emprego/como-funciona-a-ordenacao-da-gupy) destaca Experiência e Habilidades; a central de ajuda para candidatos lista seis critérios e deixa habilidades para a ordenação personalizada; as páginas de suporte para empresas, de 04/12/2026, listam dez. Usamos as mais recentes e detalhadas.
- **PDF:** uma página diz que PDFs são [lidos como imagem](https://www.gupy.io/blog-do-emprego/boas-praticas-curriculo-gupy) e recomenda `.doc` ou `.docx`; outra recomenda também o [arquivo exportado do LinkedIn](https://www.gupy.io/blog-do-emprego/preenchimento-de-curriculo). As duas concordam em uma coluna só.

**O que você pode fazer:** preencher todos os campos que forem verdade, descrever as atividades de cada cargo (não só o título), usar o idioma da vaga e revisar o que foi importado do arquivo.

### Cada plataforma pede informações diferentes. Prepare cada uma.

Ser encontrado e ser escolhido não são a mesma coisa. Não dá para saber de fora o que pesou em cada decisão: isso muda conforme a empresa, a vaga e quem lê. Por isso, vale cuidar de todos os campos e manter a mesma história em todos.

Na Gupy, segundo páginas dela lidas em 30/12/2026:

| O que você preenche | Entra na ordenação da IA? | Como preparar |
| --- | --- | --- |
| **Currículo do perfil** | Sim. | Você [só pode ter um](<https://www.gupy.io/blog-do-emprego/boas-praticas-curriculo-gupy>), então ele vai para todas as vagas. Pense no cargo que mais quer, sem deixar de servir às outras vagas de interesse. |
| **Experiências** | Sim, em toda vaga. | Descreva as atividades, as ferramentas e os [resultados que elas trouxeram](<https://www.gupy.io/blog-do-emprego/informacoes-no-curriculo>), com números quando existirem. Se você não tem o número, não invente: conte o que mudou. |
| **Habilidades ([até 30](<https://suporte-candidatos.gupy.io/s/article/Como-adicionar-habilidades-ao-seu-curriculo-na-Gupy?language=pt_BR>))** | Depende. [Só contam se a empresa cadastrou habilidades na vaga](<https://suporte.gupy.io/s/suporte/article/Como-a-Gupy-IA-ordena-as-pessoas-candidatas>). | Preencha com o que é verdade e aparece nas suas experiências. |
| **Personalizar candidatura (Apresente-se)**, até 1.500 caracteres | [Não](<https://suporte-candidatos.gupy.io/s/article/Como-personalizar-sua-candidatura?language=pt_BR>). O texto é enviado ao RH da empresa. | É opcional e muda a cada vaga. Ligue um ou dois resultados seus ao desafio descrito no anúncio. Dá para alterar depois de enviar. |
| **Perguntas da empresa** | Não estão entre os [dez critérios](<https://suporte.gupy.io/s/suporte/article/Como-a-Gupy-IA-ordena-as-pessoas-candidatas>), mas as [eliminatórias](<https://www.gupy.io/blog-do-emprego/como-funciona-a-ordenacao-da-gupy>) podem eliminar. | Leia com calma: a resposta [não pode ser editada depois do envio](<https://conteudos.gupy.io/hubfs/Ebook_Manual_completo_para_conquistar_a_vaga_dos_sonhos_2.pdf>). |

**Ficar fora da ordenação não quer dizer pesar menos.** Uma pessoa pode aparecer no alto da lista e avançar por causa do Apresente-se, por exemplo. A Gupy não publica quantas pessoas do RH leem esse texto nem quanto ele pesa.

**Banco de Talentos Gupy: empresas também podem achar você sem candidatura.** Segundo páginas lidas em 31/12/2026:

- **Como funciona:** quem recruta [procura perfis com filtros ou recebe recomendações](<https://suporte.gupy.io/s/suporte/article/O-que-e-o-Banco-de-Talentos-Gupy?language=pt_BR>) e pode incluir você em uma vaga. Isso não garante entrevista.
- **Pode já estar ligado:** ao concluir uma candidatura, seu currículo [entra no banco automaticamente](<https://suporte-candidatos.gupy.io/s/article/Como-aumentar-a-possibilidade-de-seu-perfil-ser-localizado-por-uma-recrutadora-atraves-do-Banco-de-Talentos-Gupy?language=pt_BR>), e uma mensagem avisa no final. Dados de diversidade só entram se você escolher.
- **Como mudar:** no Portal de Vagas, em **Minha conta > Gerenciar compartilhamento com o Banco de Talentos Gupy**. Se você sair, [não aparece mais nas buscas nem recebe indicações](<https://suporte-candidatos.gupy.io/s/article/Estou-recebendo-e-mails-que-nao-sao-sobre-o-meu-processo-seletivo-O-que-sao?language=pt_BR>).
- **Se quiser que achem você:** mantenha o currículo atualizado e acompanhe o e-mail e a área **Minhas candidaturas**. Quando uma empresa inclui você em uma vaga, [ainda pode faltar responder às perguntas dela](<https://suporte-candidatos.gupy.io/s/article/Estou-recebendo-e-mails-que-nao-sao-sobre-o-meu-processo-seletivo-O-que-sao?language=pt_BR>), e ela passa a ver seus dados de contato.

Na Sólides, segundo páginas dela lidas em 31/12/2026:

| O que você preenche | O que a Sólides informa | Como preparar |
| --- | --- | --- |
| **Perguntas da empresa** | Podem aparecer [no envio](https://ajuda.solides.com.br/hc/pt-br/articles/15662669892749-Como-se-candidatar-e-acessar-as-vagas-atrav%C3%A9s-do-Portal-S%C3%B3lides-Vagas) ou [chegar depois, por e-mail](https://ajuda.solides.com.br/hc/pt-br/articles/47708758141325-Como-funciona-a-Nova-Candidatura-Simplificada). Em uma candidatura que vimos, a tela avisava que elas eram eliminatórias e não podiam ser editadas. | Leia todas antes de escrever e responda só o que é verdade. Confira a resposta antes de salvar. |
| **"Habilidades para a vaga"** | São as que a empresa pede naquele anúncio. Você marca Nenhum, Básico, Intermediário ou Avançado em cada uma. Na mesma candidatura, a tela dizia que elas eram eliminatórias. Quem define os critérios e as regras de eliminação automática é [a empresa da vaga](<https://solides.com.br/wp-content/uploads/2026/12/TERMO-DE-CONDICOES-ESPECIFICAS-RECRUTAMENTO-E-SELECAO-ATS-1.pdf>), não a Sólides, e o anúncio pode não dizer qual nível elimina. | Alguns anúncios mostram o nível pedido ao lado de cada habilidade: leia antes. Marque o nível que você consegue explicar com um exemplo na entrevista. |
| **"Suas habilidades"** | São as do seu perfil, também com nível. Na lista que vimos, quase todas eram comportamentais, com poucas ferramentas, como Pacote Office. | Não conte só com essa lista para mostrar o que você sabe de técnico: escreva as ferramentas nas experiências, com o que fez com elas. Se a mesma habilidade estiver nos dois campos, use o mesmo nível, ainda que o nome mude um pouco. |
| **Idiomas** | Na mesma candidatura, havia sete níveis, de Nenhum a Domínio Pleno, cada um com uma descrição do que a pessoa consegue fazer. | Escolha pela descrição, não pelo nome do nível. Use o mesmo nível no currículo e esteja pronto para conversar no idioma, se a vaga pedir. |
| **Pendências depois do envio** | O [e-mail automático sai uma vez só](https://ajuda.solides.com.br/hc/pt-br/articles/47708758141325-Como-funciona-a-Nova-Candidatura-Simplificada). O filtro "Pré-candidatura", em "Minhas Candidaturas", mostra o que falta. | Entre lá depois de se candidatar. Se aparecer "Continuar candidatura", ainda falta responder algo. Na tela da vaga, procure campos em vermelho: o resumo ao lado pode dizer que nada falta. |
| **Dados do perfil** | A Candidatura Rápida [usa o que já está cadastrado](https://ajuda.solides.com.br/hc/pt-br/articles/15662669892749-Como-se-candidatar-e-acessar-as-vagas-atrav%C3%A9s-do-Portal-S%C3%B3lides-Vagas). | Atualize o perfil antes. A Candidatura Completa leva você até ele. |
| **Profiler (teste de perfil)** | É [obrigatório para o processo andar](https://ajuda.solides.com.br/hc/pt-br/articles/47708758141325-Como-funciona-a-Nova-Candidatura-Simplificada), mas pode ser pedido só depois. Leva [cerca de 7 minutos](https://ajuda.solides.com.br/hc/pt-br/articles/49668140706317-Como-preencher-o-teste-Profiler-Para-Candidatos), e a Sólides diz que não há resposta certa ou errada. | Responda com calma e sinceridade quando o pedido chegar. |

**Se você for eliminado só por uma regra automática,** pode pedir a revisão à empresa da vaga, com base no artigo 20 da LGPD. Os [termos do ATS](<https://solides.com.br/wp-content/uploads/2026/12/TERMO-DE-CONDICOES-ESPECIFICAS-RECRUTAMENTO-E-SELECAO-ATS-1.pdf>) dizem que cabe a ela atender. Isso não garante que o resultado mude.

**Seus dados na Sólides,** segundo a [política de privacidade](<https://solides.com.br/politica-de-privacidade/>) de 12/11/2026:

- Em etapas com IA, ela pode gravar voz e vídeo, e precisa do seu consentimento antes. Você pode recusar, mas não faz essa etapa. Outro jeito de participar depende de estar disponível.
- Seu currículo pode ficar no banco de talentos para vagas futuras, sem um prazo fixo na política.
- Excluir a conta é definitivo: apaga também o histórico e avisa a empresa do processo seletivo.

As perguntas mudam conforme a vaga. Algumas pedem fatos rápidos, como CNH, cidade, viagens e início imediato. Outras perguntam por uma experiência específica: diga onde e como você fez aquilo ou, se não fez, diga que não.

**Em qualquer plataforma, antes de enviar:**

- Veja se o currículo é um só para todas as vagas ou se você pode mandar um arquivo por vaga. Com um só, ele precisa servir às vagas que mais interessam. Com um por vaga, destaque o que aquele anúncio pede.
- Procure o espaço que muda a cada candidatura, como carta, mensagem ou perguntas, e use para o que o currículo não mostra.
- Confira se currículo, habilidades, respostas e texto contam a mesma história.
- Depois de enviar, veja no site e no e-mail se ficou alguma pergunta ou teste pendente.

**Não pague para participar de um processo seletivo.** Segundo páginas lidas em 31/12/2026, a Gupy [não cobra](<https://www.gupy.io/blog-do-emprego/vagas-falsas>) por cadastro, processo seletivo, curso nem certificado. A Sólides [diz o mesmo](<https://ajuda.solides.com.br/hc/pt-br/articles/15662669892749-Como-se-candidatar-e-acessar-as-vagas-atrav%C3%A9s-do-Portal-S%C3%B3lides-Vagas>) sobre vagas, exames, cursos e materiais, e [proíbe as empresas](<https://solides.com.br/wp-content/uploads/2026/12/TERMO-DE-CONDICOES-ESPECIFICAS-RECRUTAMENTO-E-SELECAO-ATS-1.pdf>) de publicar vagas que cobrem do candidato. A Catho avisa que [nenhuma empresa legítima cobra para entrevistar](<https://www.catho.com.br/carreira-sucesso/como-identificar-a-fraude-de-vagas-falsas/>). Se alguém pedir dinheiro em nome de uma empresa ou plataforma, não pague, guarde as mensagens e confira a vaga no site oficial, digitando o endereço em vez de abrir o link recebido.

Ainda não lemos páginas oficiais de outras plataformas sobre quantos currículos cada conta guarda, então não afirmamos nada sobre elas.

A Gupy e a Sólides aparecem aqui porque publicam essas explicações, não por preferência. Se você conhece uma página equivalente da Quickin ou de outra plataforma, [abra uma Issue](https://github.com/Taresu/vagaxcore/issues/new/choose).

---

## 4. Como o VagaXcore se posiciona nesse cenário

As empresas usam um ATS para organizar candidatos. O VagaXcore é como um ATS do lado de quem procura emprego: reúne vagas, compara com o seu perfil e acompanha as candidaturas.

O **VagaXcore** **não** é um simulador oficial de algoritmos proprietários de ATS e **não** atribui uma nota punitiva ao candidato.

O **Fit local (0 a 100)** faz o caminho inverso: uma **triagem transparente da vaga para você**, rodando 100% na sua máquina, para mostrar de forma aberta:

1. Quais requisitos técnicos do anúncio têm evidência real no seu currículo e quais são lacunas genuínas.
2. Se a senioridade, a área e a modalidade (remoto, híbrido ou presencial) combinam com o que você procura.
3. Quais competências aparecem com mais frequência nas vagas da sua área, para orientar seu estudo de forma honesta, sem *keyword stuffing* e sem bots de candidatura em massa.

### Como o Fit lida com os mesmos problemas

Toda triagem automática erra. A diferença é poder ver a conta. O Fit soma requisitos (45), área (20), local (20) e nível (15), e mostra o motivo de cada parte.

| Problema | O que o Fit faz | Limite |
| --- | --- | --- |
| **A vaga usa outro nome para o que você sabe** | Compara por grupos de sinônimos e siglas. | Não faz análise semântica: um termo fora dos grupos passa em branco. |
| **Um nome contém o outro** | "React Native" sozinho não conta como React. | Depende dos termos cadastrados para a sua área. |
| **Repetir palavras para subir** | Cada termo conta uma vez, mesmo repetido. | |
| **Anúncio curto ou vago** | Com menos de seis termos reconhecidos, a nota de requisitos vai para perto do meio, e a tela avisa. | Nota no meio quer dizer pouca informação, não vaga mediana. |
| **Termos genéricos em vaga de outra área** | Excel, inglês e parecidos não somam pontos quando o título é de outra área. | |
| **Diferencial tratado como obrigatório** | O que o anúncio chama de diferencial vale metade. | Depende de o anúncio separar as duas coisas. |
| **Habilidade sem comprovação** | "Evidência no perfil" quer dizer que a habilidade está no perfil que você confirmou. | O VagaXcore não verifica se é verdade. |

Indicação e salário não entram no Fit. Ele não prevê a posição na lista de nenhuma empresa. Um Fit baixo pode ser falso negativo: leia o anúncio antes de descartar uma vaga que interessa.

---

## 5. Checklist prático de formatação (Canva, Word e Gupy)

Se você mantém uma versão visual do currículo (especialmente em **Design**, feita no **Canva**, Figma ou Illustrator), vale manter também uma versão simples em texto selecionável para envio nos portais ATS:

- **Prefira coluna única e texto selecionável:** use `.pdf` gerado com texto real ou `.docx` simples. Evite salvar o currículo como imagem ou PDF achatado.
- **Evite tabelas, caixas de texto e barras de habilidade:** parsers automáticos costumam quebrar a ordem de leitura em layouts com duas colunas, ícones soltos ou gráficos de nível (ex.: 4 de 5 estrelas em Figma).
- **Mantenha contato e links no corpo do documento:** coloque e-mail, LinkedIn e link de portfólio (Behance, Dribbble, site) ou GitHub no corpo da página, fora de cabeçalhos e rodapés ocultos.
- **Espelhe a sigla e o nome por extenso (quando for real na sua experiência):** exemplo: `IAM (Identity and Access Management)` ou `UX/UI (User Experience / User Interface)`.
- **Preencha os campos estruturados da Gupy e de outros portais:** anexar o PDF não substitui o preenchimento de experiências, formação e habilidades no formulário da plataforma.
- **Use a verificação local do VagaXcore:** ao importar seu `.pdf`, `.docx`, `.txt` ou `.md` na tela **`/configurar`**, o sistema separa o que corrigir, o que vale revisar e o que só você pode conferir, com o motivo e a fonte de cada aviso, sem enviar seu arquivo para nenhum servidor. O **Guia de currículo** (`/guia-curriculo`) reúne os mesmos conselhos e funciona sem arquivo.
