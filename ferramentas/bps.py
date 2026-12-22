#!/usr/bin/env python3
"""Gera e aplica patches BPS.

Uso: bps.py cria ORIGINAL NOVO SAIDA.bps
     bps.py aplica ORIGINAL PATCH.bps SAIDA

Os trechos que já existem na ROM original são copiados dela na hora de aplicar;
o patch só leva os bytes novos.
"""
import sys
import zlib

MINIMO = 5      # menor trecho que compensa copiar


def numero(n):
    r = bytearray()
    while True:
        x = n & 0x7F
        n >>= 7
        if not n:
            r.append(x | 0x80)
            return bytes(r)
        r.append(x)
        n -= 1


def le_numero(p, i):
    n, passo = 0, 1
    while True:
        x = p[i]
        i += 1
        n += (x & 0x7F) * passo
        if x & 0x80:
            return n, i
        passo <<= 7
        n += passo


def igual(a, i, b, j):
    """Quantos bytes seguidos coincidem em a[i:] e b[j:]."""
    n = 0
    while i + n < len(a) and j + n < len(b) and a[i + n] == b[j + n]:
        n += 1
    return n


def cria(a, b):
    out = bytearray(b"BPS1" + numero(len(a)) + numero(len(b)) + numero(0))
    onde = {}
    for i in range(len(a) - MINIMO, -1, -1):
        onde[a[i:i + MINIMO]] = i
    novos = bytearray()
    pos_a = pos_b = 0

    def acao(tipo, n):
        out.extend(numero(n - 1 << 2 | tipo))

    def salto(d):
        out.extend(numero(abs(d) << 1 | (d < 0)))

    def grava_novos():
        if novos:
            acao(1, len(novos))
            out.extend(novos)
            novos.clear()

    j = 0
    while j < len(b):
        mesmo = igual(a, j, b, j)
        repete = igual(b, j - 1, b, j) if j else 0
        i = onde.get(b[j:j + MINIMO])
        copia = igual(a, i, b, j) if i is not None else 0
        n = max(mesmo, repete, copia)
        if n < MINIMO:
            novos.append(b[j])
            j += 1
            continue
        grava_novos()
        if n == mesmo:
            acao(0, n)
        elif n == repete:
            acao(3, n)
            salto(j - 1 - pos_b)
            pos_b = j - 1 + n
        else:
            acao(2, n)
            salto(i - pos_a)
            pos_a = i + n
        j += n
    grava_novos()
    out += zlib.crc32(a).to_bytes(4, "little") + zlib.crc32(b).to_bytes(4, "little")
    return bytes(out + zlib.crc32(out).to_bytes(4, "little"))


def aplica(a, p):
    if p[:4] != b"BPS1" or zlib.crc32(p[:-4]) != int.from_bytes(p[-4:], "little"):
        raise SystemExit("patch BPS inválido ou corrompido")
    tam_a, i = le_numero(p, 4)
    tam_b, i = le_numero(p, i)
    meta, i = le_numero(p, i)
    i += meta
    if len(a) != tam_a or zlib.crc32(a) != int.from_bytes(p[-12:-8], "little"):
        raise SystemExit("esta não é a ROM original que o patch espera")
    r = bytearray()
    pos = {2: 0, 3: 0}
    while i < len(p) - 12:
        x, i = le_numero(p, i)
        tipo, n = x & 3, (x >> 2) + 1
        if tipo == 0:
            r += a[len(r):len(r) + n]
        elif tipo == 1:
            r += p[i:i + n]
            i += n
        else:
            d, i = le_numero(p, i)
            pos[tipo] += -(d >> 1) if d & 1 else d >> 1
            fonte = a if tipo == 2 else r
            for _ in range(n):
                r.append(fonte[pos[tipo]])
                pos[tipo] += 1
    if len(r) != tam_b or zlib.crc32(r) != int.from_bytes(p[-8:-4], "little"):
        raise SystemExit("o resultado não confere")
    return bytes(r)


if __name__ == "__main__":
    if len(sys.argv) != 5 or sys.argv[1] not in ("cria", "aplica"):
        raise SystemExit(__doc__)
    x, y = (open(n, "rb").read() for n in sys.argv[2:4])
    saida = cria(x, y) if sys.argv[1] == "cria" else aplica(x, y)
    if sys.argv[1] == "cria":
        assert aplica(x, saida) == y
    open(sys.argv[4], "wb").write(saida)
    print("gravado %s, %d bytes" % (sys.argv[4], len(saida)))
