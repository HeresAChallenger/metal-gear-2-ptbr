#!/usr/bin/env python3
"""Fonte 8x8 em português para Metal Gear 2 (MSX2), 1 bit por ponto.

Uso: fonte_ptbr.py PASTA  -> fonte_ptbr.bin (8 bytes por letra, na ordem de
ORDEM) e fonte_ptbr.png (amostra). As letras usam as linhas 2 a 6, os acentos
as linhas 0 e 1 (com ^ e ~ a vogal encolhe para 4 linhas), e a linha 7 fica para as descidas (g, j, p, q, y, ç).
"""
import os
import sys

from PIL import Image

# cada letra: linhas 2 a 7, separadas por espaço (linhas que faltam são vazias)
BAIXO = {
    "a": ".###. ....# .#### #...# .####", "e": ".###. #...# ##### #.... .###.",
    "c": ".###. #...# #.... #...# .###.", "i": ".##.. ..#.. ..#.. ..#.. .###.",
    "o": ".###. #...# #...# #...# .###.", "u": "#...# #...# #...# #..## .##.#",
    "m": "##.#. #.#.# #.#.# #.#.# #.#.#", "n": "#.##. ##..# #...# #...# #...#",
    "r": "#.##. ##..# #.... #.... #....", "s": ".#### #.... .###. ....# ####.",
    "v": "#...# #...# #...# .#.#. ..#..", "w": "#...# #.#.# #.#.# #.#.# .#.#.",
    "x": "#...# .#.#. ..#.. .#.#. #...#", "z": "##### ...#. ..#.. .#... #####",
    "g": ".#### #...# #...# .#### ....# .###.", "p": "####. #...# #...# ####. #.... #....",
    "q": ".#### #...# #...# .#### ....# ....#", "y": "#...# #...# #...# .#### ....# .###.",
    # maiúsculas reduzidas a 5 linhas, para caber o acento
    "A": ".###. #...# ##### #...# #...#", "E": "##### #.... ####. #.... #####",
    "I": ".###. ..#.. ..#.. ..#.. .###.", "O": ".###. #...# #...# #...# .###.",
    "U": "#...# #...# #...# #...# .###.",
}
# vogais de 4 linhas (3 a 6): deixam a linha 2 vazia entre a letra e ^ ou ~
CURTA = {
    "a": ".###. .#### #...# .####", "e": ".###. ##### #.... .###.",
    "o": ".###. #...# #...# .###.", "i": ".##.. ..#.. ..#.. .###.",
    "A": ".###. #...# ##### #...#", "E": "##### ####. #.... #####",
    "O": ".###. #...# #...# .###.", "I": ".###. ..#.. ..#.. .###.",
}
# letras que ocupam desde a linha 0
ALTO = {
    "b": "#.... #.... ####. #...# #...# #...# ####.",
    "d": "....# ....# .#### #...# #...# #...# .####",
    "f": "..##. .#..# .#... ####. .#... .#... .#...",
    "h": "#.... #.... #.##. ##..# #...# #...# #...#",
    "i": "..#.. ..... .##.. ..#.. ..#.. ..#.. .###.",
    "j": "...#. ..... ..##. ...#. ...#. ...#. #..#. .##..",
    "k": "#.... #.... #..#. #.#.. ##... #.#.. #..#.",
    "l": ".##.. ..#.. ..#.. ..#.. ..#.. ..#.. .###.",
    "t": ".#... .#... ####. .#... .#... .#..# ..##.",
    "ç": "..... ..... .###. #...# #.... #...# .###. ..#..",
    "Ç": ".###. #...# #.... #.... #.... #...# .###. ..#..",
    ",": "..... ..... ..... ..... ..... ..##. ..#.. .#...",
    ".": "..... ..... ..... ..... ..... .##.. .##..",
    ":": "..... .##.. .##.. ..... .##.. .##.. .....",
    ";": "..... .##.. .##.. ..... .##.. ..#.. .#...",
    "-": "..... ..... ..... ####. ..... ..... .....",
    '"': ".#.#. .#.#. ..... ..... ..... ..... .....",
    "'": "..#.. ..#.. ..... ..... ..... ..... .....",
    "(": "...#. ..#.. .#... .#... .#... ..#.. ...#.",
    ")": ".#... ..#.. ...#. ...#. ...#. ..#.. .#...",
    "/": "....# ....# ...#. ..#.. .#... #.... #....",
    "%": "##..# ##..# ...#. ..#.. .#... #..## #..##",
    "º": ".##.. #..#. .##.. ..... ####. ..... .....",
    "ª": ".###. #..#. .###. ..... ####. ..... .....",
}
ACENTO = {
    "agudo": "...#. ..#..", "grave": ".#... ..#..",
    "circ": "..#.. .#.#.", "til": ".##.# #..#.",
}
COMPOSTAS = {
    "á": ("a", "agudo"), "à": ("a", "grave"), "â": ("a", "circ"), "ã": ("a", "til"),
    "é": ("e", "agudo"), "ê": ("e", "circ"), "í": ("i", "agudo"),
    "ó": ("o", "agudo"), "ô": ("o", "circ"), "õ": ("o", "til"), "ú": ("u", "agudo"),
}
COMPOSTAS.update({k.upper(): (b.upper(), a) for k, (b, a) in list(COMPOSTAS.items())})
ORDEM = "abcdefghijklmnopqrstuvwxyz" "áàâãéêíóôõúç" "ÁÀÂÃÉÊÍÓÔÕÚÇ" ".,;:-\"'()/%ºª"


def letra(c):
    """Os 8 bytes da letra c (coluna 0 vazia, como espaço entre letras)."""
    if c in COMPOSTAS:
        base, ac = COMPOSTAS[c]
        if ac in ("circ", "til") or base in "iI":
            linhas = ACENTO[ac].split() + ["....."] + CURTA[base].split()
        else:
            linhas = ACENTO[ac].split() + BAIXO[base].split()
    elif c in ALTO:
        linhas = ALTO[c].split()
    else:
        linhas = [".....", "....."] + BAIXO[c].split()
    linhas += ["....."] * (8 - len(linhas))
    return bytes(int("0" + l.replace("#", "1").replace(".", "0") + "00", 2) for l in linhas)


if __name__ == "__main__":
    pasta = sys.argv[1]
    dados = b"".join(letra(c) for c in ORDEM)
    open(os.path.join(pasta, "fonte_ptbr.bin"), "wb").write(dados)
    im = Image.new("RGB", (16 * 10 + 2, -(-len(ORDEM) // 16) * 10 + 2), (40, 40, 40))
    for n, c in enumerate(ORDEM):
        for y, b in enumerate(letra(c)):
            for x in range(8):
                im.putpixel((2 + n % 16 * 10 + x, 2 + n // 16 * 10 + y),
                            (255, 255, 255) if b >> (7 - x) & 1 else (0, 0, 0))
    im.resize((im.width * 5, im.height * 5), Image.NEAREST).save(os.path.join(pasta, "fonte_ptbr.png"))
