# Metal Gear 2: Solid Snake (MSX2): tradução não oficial para português do Brasil

Tradução de fãs de **Metal Gear 2: Solid Snake** (Konami, 1990, MSX2), feita a partir da versão japonesa, com acentos e cedilha.

> **Status: beta 3.** O jogo está traduzido do prólogo ao final, mas a maioria das falas do meio do jogo ainda não foi vista na tela. Se você jogar, [relate o que encontrar](../../issues/new/choose).

![Letras acentuadas desenhadas para esta tradução](docs/fonte_ptbr.png)

## O que você precisa

Um arquivo da ROM japonesa original (RC-767), feito a partir do seu próprio cartucho. **Este repositório não contém o jogo**, e pedidos de ROM serão fechados.

| | Tamanho | SHA-256 |
|---|---|---|
| ROM japonesa original | 524.288 bytes | `43b7fab533abeb87313919ec1fc7bc732d7b0ebfacede1e4f89d8295160384f2` |
| ROM em português (beta 3) | 1.048.576 bytes | `4da717398ebdb1de09a4b04cab959089285a5d4b56994546e09d564a48d8e6d7` |

O patch não serve para ROMs já traduzidas para outra língua.

## Como aplicar

1. Baixe [`patch/MG2-ptbr-beta3.bps`](patch/MG2-ptbr-beta3.bps).
2. Abra o [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/) no navegador ou o Floating IPS (Flips) no computador. O Lunar IPS não abre arquivos BPS.
3. Escolha a ROM japonesa original e o patch, e salve o resultado com outro nome.

Se o programa avisar que a ROM não confere, compare o SHA-256 dela com o da tabela.

## Como jogar

**openMSX e blueMSX:** abra a ROM nova como cartucho e escolha o mapper **Konami SCC**.

**MiSTer FPGA (core MSX):** copie a ROM nova para a pasta de jogos do core e carregue-a no mesmo slot e com as mesmas opções da original. É preciso ter o módulo SDRAM.

**Cartucho flash:** ainda não testado. A ROM traduzida tem 1 MB, mais que os 512 KB da original, e o cartucho precisa aceitar esse tamanho com o mapper Konami SCC. Se você testar, conte como foi.

O CRC32 da ROM em português é igual ao da original (`18B1F34B`). Isso é proposital, porque o MiSTer usa esse número para reconhecer o jogo. Para distinguir as duas, use o tamanho ou o SHA-256.

## O que já foi conferido

| Parte | Situação |
|---|---|
| Prólogo, título e primeira chamada de rádio | Vistos no emulador |
| Telas de armas e equipamentos | Vistas no emulador |
| Final | Visto no emulador, indo direto para ele, sem jogar até lá |
| Balões dos guardas | Metade vista no emulador |
| **Demais falas do jogo** | **Só conferência automática de letras e largura das janelas** |

Continuam em inglês, como no original japonês, os créditos da equipe e o menu de salvar (SAVE, LOAD, PASSWORD, DISK).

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
