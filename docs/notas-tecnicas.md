# Notas técnicas

A base destas notas é o estudo [antxiko/MetalGear2-disassembly](https://github.com/antxiko/MetalGear2-disassembly). Os endereços usam o formato banco:endereço, com bancos de 8 KB, em hexadecimal depois dos dois-pontos.

## ROM

- Original: 512 KB, mapper Konami SCC, 64 bancos.
- Em português: também 512 KB. As falas vão comprimidas para o lugar das japonesas, para o espaço dos kanji do prólogo (banco 60) e para o fim, sem uso, dos bancos 58 e 61.
- `iguala_crc()` ajusta os 4 últimos bytes, sem uso, para manter o CRC32 da original. O core de MSX do MiSTer escolhe o mapper por esse número.

## Falas

- No original, bancos 48 e 49 (rádio) e 50 e 51 (cenas, itens, nomes e menus), sem compressão.
- Códigos: `FF` fim; `FE` nova linha; `FD` espera tecla; `FC` abre outra janela; `FB` espera e termina; `76` a `7F` e `D4` a `DF` dizem quem fala. Um primeiro byte menor que 4 é a velocidade.
- No lugar de cada mensagem original ficam os 2 primeiros bytes dela, o banco novo e o ponteiro. A rotina em 01:6671 (`hook512.asm`, `letra512.asm`) segue esse ponteiro e guarda o banco em `F39A`.
- A compressão troca pares de códigos por um só, em até 12 níveis (`comprime()`): 41.278 bytes viram 24.374. A rotina em 60:8770 (`decodifica.asm`) devolve uma letra por vez, com tabelas em 60:8800 e 60:8900 e pilha a partir de `F39B`. O `monta.py` expande cada fala de volta e compara antes de gravar.
- A janela tem 4 linhas, de 21 letras (16 na estreita). A última linha perde uma letra para o cursor.
- Nomes de quem fala com mais de 5 letras usam letras estreitas, duas por caractere.

## Fonte

- Letras de 8 x 8 no banco 46: 97E2 (códigos `00` a `75`), 9B92 (`80` a `D3`) e 9E32 (`E0` a `ED`).
- As letras de `fonte_ptbr.py` ocupam o lugar dos kana.
- Com `--maiusculas`, os textos e os códigos são os mesmos e só muda o desenho: o código de "a" mostra um "A". Mudam os bancos 46 (fonte), 60 (cópia do prólogo) e 63 (acerto do CRC32).
- Nessa variante, as letras acentuadas têm 5 linhas, mais 2 de acento e 1 de vão. 1, P, Q, R, V e W têm desenho próprio, e as outras maiúsculas são copiadas da ROM.

## Marcador, alerta e abertura

- ENERGIA usa 4 caracteres novos (`D8` a `DB`), que com a lista de desenhos e o mosaico ficam em 46:9DAA, no lugar de kana sem uso.
- VIDA e NÍVEL são redesenhados sobre os rótulos da janela de alerta (`rotulo_alerta()`).
- As funções da equipe na abertura ficam em 58:BC64 (`cargos()`). Ç, Ã e Â ocupam o lugar de B, W e Y pequenos, sem uso.

## Prólogo e final

- O prólogo original usa kanji desenhados no banco 60. Eles dão lugar à fonte de 8 x 8. O leitor novo fica em 14:A7DE.
- `elenco()` regrava os nomes do elenco em 54:BCE1.
- A conversa do final corre sozinha e só aceita uma janela por fala.

## Patch

O patch é BPS porque esse formato copia da ROM do usuário os trechos do jogo original e confere se a ROM é a certa.
