# Como contribuir

## Relatar um erro

Use um dos [formulários](../../issues/new/choose). Um erro por relato facilita a correção.

**Não envie ROMs, links para ROMs nem o texto japonês extraído do jogo**, em relatos ou em pull requests. Capturas de tela podem.

## Corrigir um texto

Os textos em português ficam em `ferramentas/`:

- `textos.txt`: as falas, uma por linha, no formato endereço, tabulação, texto.
- `letreiros.txt`: nomes de quem fala, itens, armas e descrições. A `/` muda de linha.
- `prologo.txt`: as telas de história antes do título.

Nas falas, `[0]` indica quem fala, `{p}` espera uma tecla, `{j}` abre outra janela e `{v2}` muda a velocidade. Não altere o endereço nem essas marcas. A quebra de linha das falas é automática.

Basta editar o arquivo e abrir um pull request. Não é preciso saber programar nem gerar o patch.

## Gerar a ROM e o patch

Com Python 3, a biblioteca Pillow e a sua ROM japonesa original:

```sh
cd ferramentas
python3 monta.py original.rom textos.txt letreiros.txt saida.rom
python3 bps.py cria original.rom saida.rom novo.bps
```

Para a variante só com maiúsculas, acrescente `--maiusculas` ao fim da linha do `monta.py`.

O `monta.py` para com uma mensagem se um texto usar letra que não existe na fonte ou não couber no lugar. Os detalhes estão em [docs/notas-tecnicas.md](docs/notas-tecnicas.md).
