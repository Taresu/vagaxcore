# Roadmap: o que vem no VagaXcore

O que já saiu, o que vem na próxima versão e o que ainda está em estudo. A ordem mostra a prioridade. Não há datas, porque o projeto é mantido por uma pessoa e cada mudança só sai depois de testada.

## Já saiu

A versão publicada é a **1.1.0**. Ela trouxe:

- **Onde você usou cada competência:** o app mostra o que leu no currículo, e você confere e corrige. Ainda não muda o Fit.
- **Guia de currículo**, com a fonte de cada conselho ou o aviso de que é sugestão nossa.
- **Guias no site**, com busca.
- **Licença AGPL-3.0**, que mantém aberto o código de versões modificadas.
- **Como desinstalar** e a quais sites o app se conecta.
- **Vagas repetidas da Gupy:** a mesma vaga, vinda de sites diferentes, aparece uma vez só.
- **Empate sem favorecer plataforma:** a ordem entre vagas com o mesmo Fit não depende do site de onde vieram.
- **Vaga antiga com inscrição aberta:** ela não é mais descartada pela idade quando o anúncio informa o prazo.
- **Textos para enganar IA:** o app reconhece mais frases que tentam dar ordens a um assistente de IA dentro do anúncio.

O que mudou em cada versão está no [histórico de versões](../CHANGELOG.md).

## Próxima versão: 1.2.0

Ícone ao lado do relógio, uma área nova e a tabela de fontes mais clara.

### Ícone ao lado do relógio (Windows, Linux e macOS)

Abrir, buscar vagas, conferir atualizações e encerrar o app pela bandeja do sistema (ou barra superior no macOS), sem manter uma janela de terminal aberta. No Linux, onde o ambiente não tiver bandeja, o app continua abrindo como hoje.

### Área "Suporte e atendimento de TI"

Buscas e termos para help desk, service desk, N1 e N2.

### Tabela de saúde das fontes mais clara

Em Mercado, mostrar a data da coleta, nomes e status em português, separar vagas encontradas de mantidas com o motivo do descarte e avisar quando a fonte depende de um pacote opcional.

## Depois

### 1.3.0: novo Fit

Hoje, Requisitos só compara termos, e mais da metade da nota vem das suas preferências. A nota vai passar a vir do que a vaga pede e do que o seu currículo mostra.

- Separar o que é obrigatório do que é diferencial e ler o nível pedido.
- Mostrar "dados insuficientes" quando o anúncio diz pouco, em vez de um número.
- Mostrar quais requisitos o app não conseguiu conferir.
- Comparar a nota nova com a antiga em vagas avaliadas à mão antes de trocar.

### 1.4.0: análise do currículo

- Apontar o que vale revisar em cada experiência, com o trecho e o motivo. Sem nota.
- Lembrar, antes do envio, o que cada plataforma pede.

## Em estudo

Ideias que ainda dependem de teste, de desenho ou de autorização. Podem mudar ou não sair.

- **Currículo por vaga:** destacar o que você declara e consegue explicar em uma entrevista, com revisão de cada mudança.
- **Respostas comuns para copiar:** pretensão salarial, disponibilidade e outras perguntas que se repetem nos formulários.
- **Novas fontes de vagas**, só com acesso público e termos que permitam.
- **Vagas afirmativas:** separar as reservadas das que só incentivam ou aceitam a candidatura.
- **Entender o que dá retorno:** ver em que etapa as candidaturas param.

## O que não vamos fazer

- Candidatura automática.
- Login ou cookie da sua conta em sites de vagas.
- Pontos no Fit ou posição melhor por causa da plataforma.
- Nota que finge ser a de um sistema de recrutamento.

## Como sugerir

Conte o problema em uma [Issue no GitHub](https://github.com/Taresu/vagaxcore/issues). O detalhe técnico de cada item está na [Issue #71](https://github.com/Taresu/vagaxcore/issues/71).
