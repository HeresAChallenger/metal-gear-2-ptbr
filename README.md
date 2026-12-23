# Metal Gear 2: Solid Snake (MSX2): tradução não oficial para português do Brasil

Tradução de fãs de **Metal Gear 2: Solid Snake** (Konami, 1990, MSX2), feita a partir da versão japonesa, com acentos e cedilha.

**Há duas versões:** a normal, com maiúsculas e minúsculas, e uma **com a tipografia da Konami**, toda em maiúsculas. [Veja qual escolher](#qual-patch-escolher).

> **Status: beta 6.** O jogo está traduzido do prólogo ao final, mas a maioria das falas do meio do jogo ainda não foi vista na tela. Se você jogar, [relate o que encontrar](../../issues/new/choose).

![Letras acentuadas desenhadas para esta tradução](docs/fonte_ptbr.png)

## O que você precisa

Um arquivo da ROM japonesa original (RC-767), feito a partir do seu próprio cartucho. **Este repositório não contém o jogo**, e pedidos de ROM serão fechados.

| | Tamanho | SHA-256 |
|---|---|---|
| ROM japonesa original | 524.288 bytes | `43b7fab533abeb87313919ec1fc7bc732d7b0ebfacede1e4f89d8295160384f2` |
| ROM em português (beta 6) | 524.288 bytes | `c3ef541728c6777f226b569966801b87c4694a908eeb203927d706d2adc28564` |
| ROM em português (beta 6, tipografia da Konami) | 524.288 bytes | `ab71665f3b6e080a7314756d6a511115b9d06542444c77d6d6afec0dd47de552` |

Aplique o patch sempre na ROM japonesa original, nunca numa ROM já traduzida, nem na de uma beta anterior.

## Qual patch escolher

A tradução é a mesma nos dois. Só mudam as letras. Use um ou outro, nunca os dois juntos.

- [`patch/MG2-ptbr-beta6.bps`](patch/MG2-ptbr-beta6.bps): versão normal, com maiúsculas e minúsculas.
- [`patch/MG2-ptbr-beta6-maiusculas.bps`](patch/MG2-ptbr-beta6-maiusculas.bps): versão **com a tipografia da Konami**, só com maiúsculas. As letras com acento são um pouco mais baixas, para caber no espaço de cada letra.

## Como aplicar

1. Baixe um dos dois patches acima.
2. Abra o [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/) no navegador ou o Floating IPS (Flips) no computador. O Lunar IPS não abre arquivos BPS.
3. Escolha a ROM japonesa original e o patch, e salve o resultado com outro nome.

Se o programa avisar que a ROM não confere, compare o SHA-256 dela com o da tabela.

## Como jogar

**openMSX e blueMSX:** abra a ROM nova como cartucho e escolha o mapper **Konami SCC**.

**MiSTer FPGA (core MSX):** copie a ROM nova para a pasta de jogos do core e carregue-a no mesmo slot e com as mesmas opções da original. É preciso ter o módulo SDRAM. A versão normal da beta 6 foi testada no MiSTer e funciona. A versão com a tipografia da Konami ainda não foi testada nele.

**MSX real, com cartucho flash:** ainda não testado. Desde a beta 4 a ROM traduzida tem 512 KB, como a original, que é o limite do mapper Konami SCC. O cartucho precisa aceitar esse mapper e ter o chip SCC ou compatível para a música sair completa. Se você testar, conte como foi.

O CRC32 da ROM em português é igual ao da original (`18B1F34B`). Isso é proposital, porque o MiSTer usa esse número para reconhecer o jogo. O tamanho também é igual. Para distinguir as duas, use o SHA-256.

## O que já foi conferido

A tabela vale para a versão normal. Na versão com a tipografia da Konami, foram vistos no emulador o prólogo, a primeira chamada de rádio e o final.

| Parte | Situação |
|---|---|
| Prólogo, créditos da abertura, título e primeira chamada de rádio | Vistos no emulador |
| Telas de armas e equipamentos | Vistas no emulador |
| Final | Visto no emulador, indo direto para ele, sem jogar até lá |
| Janela de alerta | Vista no emulador, com o alerta forçado |
| Balões dos guardas | Metade vista no emulador |
| **Demais falas do jogo** | **Só conferência automática de letras e largura das janelas** |

Continuam como no original japonês: os créditos da equipe no final, PAUSE, o menu de salvar (SAVE, LOAD, PASSWORD, DISK) e, na janela de alerta, TIME e os ideogramas.

## Encontrou um erro?

Quem joga ajuda a terminar a tradução. [Abra um relato](../../issues/new/choose) se vir:

- erro de português, frase estranha ou tradução errada;
- texto cortado, fora da janela ou com letra trocada;
- texto que ficou em japonês;
- travamento, tela corrompida ou qualquer coisa que não aconteça no jogo original.

Mande uma foto ou captura da tela e diga em que parte do jogo estava. Antes, veja se [alguém já relatou](../../issues) o mesmo erro. Para propor a correção você mesmo, leia o [CONTRIBUTING.md](CONTRIBUTING.md).

## Créditos e aviso legal

**Projeto e curadoria:** Rafael "Riris" Barbosa ([@HeresAChallenger](https://github.com/HeresAChallenger)).

**Coautoria:** Claude (Anthropic), que fez a maior parte do trabalho técnico e da tradução.

**Agradecimentos:**

- [antxiko/MetalGear2-disassembly](https://github.com/antxiko/MetalGear2-disassembly), o estudo comentado do código do jogo que mostrou como os textos são gravados.
- Maarten ter Huurne e Takamichi Suzukawa, autores da tradução inglesa, e BiFi, que a corrigiu depois. Ela foi consultada para montar os nomes do elenco no final. Nenhum texto ou código dela foi copiado.

Metal Gear 2: Solid Snake pertence à Konami. Este é um projeto de fãs, gratuito, sem fins comerciais e sem vínculo com a Konami nem apoio dela.

As ferramentas têm [licença MIT](LICENSE). A licença não cobre o jogo, nem a tradução dos textos dele.
