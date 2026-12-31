# Decisões técnicas

[Read in English](DECISOES.en.md)

Por que o VagaXcore foi feito assim. Cada item diz o problema, a escolha e o que ela custa. Antes de mudar uma destas partes, leia o motivo: algumas parecem estranhas de propósito.

## Os dados ficam no computador da pessoa

- **Problema:** um currículo junta contato e histórico profissional. Um servidor com muitos deles vira alvo.
- **Escolha:** tudo fica em `data/`, no computador da pessoa. O projeto não tem servidor com esses dados nem telemetria.
- **Custo:** a pessoa cuida do próprio backup, e nós não sabemos quantas pessoas usam nem onde o app falha, a menos que alguém conte.

## A nota segue regras fixas

- **Problema:** uma nota sem motivo não ajuda a decidir se vale se candidatar.
- **Escolha:** quatro critérios somam de 0 a 100 (`scoring/fit_engine.py`). A mesma vaga com o mesmo perfil dá a mesma nota, e cada ponto tem uma explicação.
- **Custo:** o Fit só reconhece os termos cadastrados nos pacotes (`packs/`). Um sinônimo que falta conta como lacuna até alguém incluir.

## Data publicada e data em que o app viu a vaga são coisas diferentes

- **Problema:** uma vaga antiga que o app só encontrou hoje pareceria nova.
- **Escolha:** `core/freshness.py` guarda as duas separadas. A tela só mostra "Publicada" quando a fonte informa a data. Sem isso, mostra "Data não verificada".
- **Custo:** muitas vagas ficam sem data, porque nem toda fonte informa.

## A atualização confere uma assinatura feita fora do GitHub

- **Problema:** o GitHub calcula o SHA-256 de qualquer arquivo publicado. Isso detecta um download corrompido, mas não uma versão publicada por quem invadiu a conta.
- **Escolha:** cada versão é assinada com uma chave minisign (Ed25519) que fica fora do GitHub. O atualizador traz a chave pública e recusa o que não conferir. Em instalações com Git, quem confere é o próprio Git.
- **Custo:** publicar exige assinar os arquivos à mão. Se a chave se perder, trocar por outra pede uma versão assinada com a antiga. A minisign também não remove o aviso do SmartScreen, que depende de outro tipo de assinatura.

## O `.bat` da atualização fica num bloco só

- **Problema:** o `cmd.exe` lê o `.bat` aos poucos, enquanto executa. A atualização troca esse arquivo no meio da execução, e o `cmd` continuaria a partir de um ponto que não existe mais.
- **Escolha:** em `iniciar-windows.bat`, tudo entre o fim do programa e o salto para `:run` fica dentro de um único bloco `if ( ... )`, que o `cmd` carrega inteiro antes de executar. O `iniciar-linux.sh` usa a mesma ideia com `{ ... }`.
- **Custo:** o trecho é mais difícil de ler, e separar as linhas do bloco quebra a atualização.

## Arquivos são trocados de uma vez e com trava

- **Problema:** uma queda de energia no meio da gravação deixaria um arquivo pela metade, e a coleta agendada pode gravar ao mesmo tempo que o app aberto. `fcntl` não existe no Windows.
- **Escolha:** o texto vai para um arquivo temporário, que depois substitui o original (`atomic_write_text`). A trava usa `filelock`, que funciona em Windows, macOS e Linux. No Windows, a troca é tentada de novo quando outro programa segura o arquivo por um instante.
- **Custo:** aparecem arquivos `.lock` ao lado dos dados.

## A página da empresa é lida pelo endereço já conferido

- **Problema:** na leitura opcional de páginas de empresas, um link malicioso poderia apontar para o roteador ou para um serviço local. Conferir o endereço e depois consultar o DNS de novo abriria espaço para a segunda resposta ser outra (*DNS rebinding*).
- **Escolha:** `sources/employer_page.py` consulta o DNS uma vez, recusa endereços internos ou reservados e conecta exatamente ao endereço conferido.
- **Custo:** páginas que só existem numa rede interna não são lidas.
