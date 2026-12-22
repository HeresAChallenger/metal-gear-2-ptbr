#!/usr/bin/env python3
"""Monta o Metal Gear 2 em português a partir da ROM japonesa original.

Uso: monta.py ROM_JP textos.txt letreiros.txt SAIDA.rom [--teste]

- Os kana da fonte (bancos 46-47) dão lugar às letras de fonte_ptbr.py.
- A ROM passa de 512 KB para 1 MB; as mensagens vão para os bancos 64 em diante.
  No lugar da mensagem original fica [byte 0][byte 1][banco][ponteiro], que a
  rotina nova em p01:6671 segue. Os bytes 0 e 1 continuam lá porque o jogo lê o
  segundo para saber quem fala.
- textos.txt: "48:9636<TAB>texto". [n] = quem fala, {p} = espera tecla e limpa,
  {j} = nova janela, {vN} = velocidade. A quebra de linha é automática.
- letreiros.txt: "51:B2C4<TAB>texto", com / para mudar de linha.
- prologo.txt: as telas de história antes do título.
--teste: mensagem sem tradução mostra o seu endereço, em vez de dar erro.
"""
import hashlib
import json
import os
import re
import sys
import zlib

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from fonte_ptbr import ORDEM, letra  # noqa: E402

SHA_JP = "43b7fab533abeb87313919ec1fc7bc732d7b0ebfacede1e4f89d8295160384f2"
BANCO = 0x2000
MOTOR = bytes.fromhex("f53a9af3c33c413a97cab720123aafcab7200c3a01cafe042005cd1d411803cd224123237e329af3237e23666f18d10e0218060e0118020e04212de27ea7201a3a07cae63028093601c9")
MAPA = json.load(open(os.path.join(AQUI, "mapa_textos.json")))

LIVRES = list(range(0x25, 0x76)) + list(range(0x80, 0xD4))
COD = {" ": 0, "!": 0xE0, "?": 0xE1, "→": 0xEA}
COD.update({c: 1 + i for i, c in enumerate("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ")})
COD.update({c: LIVRES[i] for i, c in enumerate(ORDEM)})

# letras de 3 pontos de largura, duas por caractere, para nomes de mais de 5 letras
ESTREITA = {
    "A": "010 101 101 111 101 101 101", "B": "110 101 101 110 101 101 110",
    "C": "011 100 100 100 100 100 011", "D": "110 101 101 101 101 101 110",
    "E": "111 100 100 110 100 100 111", "G": "011 100 100 101 101 101 011",
    "H": "101 101 101 111 101 101 101", "I": "111 010 010 010 010 010 111",
    "K": "101 101 101 110 101 101 101", "L": "100 100 100 100 100 100 111",
    "M": "101 111 111 101 101 101 101", "N": "101 111 111 111 111 101 101",
    "O": "010 101 101 101 101 101 010", "P": "110 101 101 110 100 100 100",
    "R": "110 101 101 110 101 101 101", "S": "011 100 100 010 001 001 110",
    "T": "111 010 010 010 010 010 010", "U": "101 101 101 101 101 101 111", "V": "101 101 101 101 101 101 010",
    "Ç": "011 100 100 100 100 011 010",
}
# depois do nome de quem fala o jogo escreve 『 (0xE2) e, no fim da fala, 』 (0xE3)
MARCAS = {0xE2: bytes([0, 0x60, 0x60, 0, 0x60, 0x60, 0, 0]), 0xE3: bytes(8)}


class Rom:
    def __init__(self, dados):
        self.d = bytearray(dados)

    @staticmethod
    def pos(banco, end):
        """Posição no arquivo do endereço 0x4000-0xBFFF do banco dado."""
        return banco * BANCO + (end & 0x1FFF)

    @staticmethod
    def par(espaco, end):
        return espaco + (end >= 0xA000)

    def poe(self, banco, end, dados):
        p = self.pos(banco, end)
        self.d[p:p + len(dados)] = dados

    def poe_par(self, espaco, end, dados):
        for i, b in enumerate(dados):
            self.d[self.pos(self.par(espaco, end + i), end + i)] = b

    def le_par(self, espaco, end, n):
        return bytes(self.d[self.pos(self.par(espaco, end + i), end + i)] for i in range(n))


def le_textos(nome):
    r = {}
    for n, l in enumerate(open(nome, encoding="utf-8"), 1):
        l = l.rstrip("\n")
        if not l or l.startswith("#"):
            continue
        ident, sep, texto = l.partition("\t")
        if not sep or ident in r:
            raise SystemExit("%s:%d: linha sem tabulação ou repetida: %s" % (nome, n, ident))
        r[ident] = texto
    return r


def codifica(texto):
    try:
        return bytes(COD[c] for c in texto)
    except KeyError as e:
        raise SystemExit("letra sem desenho na fonte: %s em %r" % (e, texto))


def quebra(texto, largura):
    """Janelas de até 4 linhas; a quarta deixa o último lugar para o cursor.

    Usa o menor número de janelas e, entre as divisões possíveis, a que corta
    em fim de frase ou vírgula e não deixa uma janela quase vazia.
    """
    palavras = texto.split()
    for p in palavras:
        if len(p) > largura - 1:
            raise SystemExit("palavra maior que a janela: " + p)
    n = len(palavras)
    melhor = [None] * n + [(0, 0, [])]
    for i in range(n - 1, -1, -1):
        linhas = [""]
        for j in range(i, n):
            p = palavras[j]
            junta = linhas[-1] + (" " if linhas[-1] else "") + p
            if len(junta) <= largura - (len(linhas) == 4):
                linhas[-1] = junta
            elif len(linhas) < 4:
                linhas.append(p)
            else:
                break
            jan, custo, resto = melhor[j + 1]
            if j + 1 < n:
                custo += 0 if p[-1] in ".!?" else 4 if p[-1] in ",:;" else 10
            custo += 8 if len(linhas) == 1 and (i or j + 1 < n) else 0
            cand = (jan + 1, custo, [list(linhas)] + resto)
            if melhor[i] is None or cand[:2] < melhor[i][:2]:
                melhor[i] = cand
    return melhor[0][2]


def mensagem(texto, m):
    """Os bytes da mensagem m (ficha de mapa_textos.json) com o texto dado."""
    out = bytearray()
    if m["vel"] is not None:
        out.append(m["vel"])
    novo = True
    for parte in re.split(r"(\{p\}|\{j\}|\{v\d\}|\[\d+\])", texto):
        if not parte.strip():
            continue
        if parte == "{p}":
            out.append(0xFD)
            novo = True
        elif parte == "{j}":
            out.append(0xFC)
            novo = True
        elif parte.startswith("{v"):
            out.append(int(parte[2]))
        elif parte.startswith("["):
            n = int(parte[1:-1])
            if not novo:
                out.append(0xFE)
            out.append(0x76 + n if n < 10 else 0xD4 + n - 10)
        else:
            for k, janela in enumerate(quebra(parte, m["larg"])):
                if k:
                    out.append(0xFD)
                out += b"\xfe".join(codifica(l) for l in janela)
            novo = False
    out.append(0xFB if m["fim"] == "espfim" else 0xFF)
    return bytes(out)


def fonte(rom):
    for c in ORDEM:
        poe_letra(rom, COD[c], letra(c))
    for cod, g in MARCAS.items():
        poe_letra(rom, cod, g)


def end_letra(cod):
    """O endereço do desenho de uma letra no banco 46."""
    if cod < 0x76:
        return 0x97E2 + cod * 8
    if 0x80 <= cod < 0xD4:
        return 0x9B92 + (cod - 0x80) * 8
    return 0x9E32 + (cod - 0xE0) * 8


def poe_letra(rom, cod, g):
    rom.poe(46, end_letra(cod), g)


def motor(rom):
    rom.poe(1, 0x666A, MOTOR)
    rom.poe(1, 0x6547, bytes([0x71, 0x66]))                    # call 6671
    rom.poe(1, 0x65AE, bytes([0x9D, 0x66, 0xA1, 0x66, 0x99, 0x66]))


def nome_estreito(rom, nome, usados):
    """Os códigos de um nome comprido, em caracteres de duas letras."""
    r = bytearray()
    for i in range(0, len(nome), 2):
        dupla = nome[i:i + 2]
        if dupla not in usados:
            cod = LIVRES[len(ORDEM) + len(usados)]
            g = [ESTREITA[c].split() for c in dupla] + [["000"] * 7] * (2 - len(dupla))
            poe_letra(rom, cod, bytes(int("%s0%s0" % (g[0][y], g[1][y]), 2) for y in range(7)) + b"\0")
            usados[dupla] = cod
        r.append(usados[dupla])
    return bytes(r)


# falas dos guardas (p12:7601, [ponteiro][margem]) e a largura de cada balão
GUARDAS = [("Nada aqui", 88), ("Um rato", 88), ("Um ruído?", 88), ("Hein?", 56), ("Tudo ok", 56),
           ("Sentido", 56), ("Atchim!", 56), ("Ai!", 56), ("Snake!", 56), ("Já é tarde", 88),
           ("Ainda não", 88), ("Sna..ke", 88)]


def fixos(rom):
    """Textos curtos fora dos bancos 48-51, no lugar dos originais."""
    a = 0x7625
    for i, (texto, balao) in enumerate(GUARDAS):
        margem = (balao - 8 * len(texto)) // 2
        rom.poe(12, 0x7601 + 3 * i, bytes([a & 0xFF, a >> 8, margem]))
        rom.poe(12, a, codifica(texto) + b"\xff")
        a += len(texto) + 1
    if a > 0x7688:
        raise SystemExit("falas dos guardas não cabem")
    rom.poe(8, 0xBD14, codifica("Vai lá!") + b"\xff")


# prólogo (p14:A323-A51E): em cada tela, onde está o LD HL,lista / LD A,ritmo / LD DE,posição
TELAS = [0xA326, 0xA353, 0xA3A0, 0xA3BC, 0xA3D6, 0xA414, 0xA430, 0xA44A, 0xA48A, 0xA4A5, 0xA4ED, 0xA50A]
BANCO_PROLOGO = 126


def quebra_linhas(texto, largura):
    linhas = []
    for parte in texto.split("/"):
        linhas.append("")
        for p in parte.split():
            junta = (linhas[-1] + " " + p).strip()
            if len(junta) <= largura:
                linhas[-1] = junta
            else:
                linhas.append(p)
    return linhas


def prologo(rom, nome):
    """As telas de história: letras de 8 x 8 no lugar dos kanji de 16 x 16."""
    # os kanji do banco 60 dão lugar à fonte do jogo, já trocada, com os mesmos códigos
    for cod in list(range(0x76)) + list(range(0x80, 0xD4)) + list(range(0xE0, 0xEE)):
        rom.poe(60, 0x8000 + 8 * cod, rom.le_par(46, end_letra(cod), 8))
    # desenho: origem (código & 31, código >> 5), 8 pontos por letra, 12 por linha,
    # com fundo preto (0xC0 em vez de 0xC8) para o texto se ler por cima das figuras
    rom.poe(14, 0xA582, bytes.fromhex("79e61f07070767" "790f0fe6386f" "3a37ca878787" "ed5b33ca8257" "010808" "3ec0"))
    rom.poe(14, 0xA5BB, b"\x0c")
    # a paleta do desenho começa a subir na primeira letra
    rom.poe(14, 0xA37C, b"\0")
    rom.poe(14, 0xA4C8, b"\0")
    # leitura da lista em BANCO_PROLOGO: põe o banco em 0x8000 e devolve o 13
    rom.poe(14, 0xA570, bytes.fromhex("cddea7" + "00" * 5))
    rom.poe(14, 0xA7DE, bytes([0xF3, 0x3E, BANCO_PROLOGO, 0x32, 0x00, 0x90, 0x2A, 0x31, 0xCA, 0x7E, 0x23, 0x22,
                               0x31, 0xCA, 0xF5, 0x3E, 13, 0x32, 0x00, 0x90, 0xF1, 0xFB, 0xC9]))
    end = 0x8000
    telas = [l.rstrip("\n").split("\t") for l in open(nome, encoding="utf-8") if l[0] != "#"]
    for onde, (n, x, y, ritmo, texto) in zip(TELAS, telas, strict=True):
        x, y = int(x), int(y)
        linhas = quebra_linhas(texto, (0xF8 - x) // 8)
        if y + 12 * len(linhas) - 4 > 0xC0:
            raise SystemExit("prólogo, tela %s: linhas demais" % n)
        dados = b"\xfe".join(codifica(l) for l in linhas) + b"\xff"
        rom.poe(BANCO_PROLOGO, end, dados)
        rom.poe(14, onde + 1, bytes([end & 0xFF, end >> 8]))
        rom.poe(14, onde + 4, bytes([int(ritmo)]))
        rom.poe(14, onde + 6, bytes([y, x]))
        end += len(dados)


# nomes do elenco, no final (p54): dois caracteres por letra e o avanço em pontos
ELENCO_LETRAS = {"A": "010208", "B": "030408", "C": "050608", "D": "070808", "E": "090a08", "F": "090b08",
                 "G": "0c0d08", "H": "0e0f08", "I": "0b0b04", "J": "101108", "K": "121308", "L": "0b0a08",
                 "M": "14150a", "N": "161708", "O": "181908", "P": "1a1b08", "R": "1a1c08", "S": "1d1e08",
                 "T": "1f2008", "V": "21220a", "W": "23240a", "X": "414208", "Y": "252008"}
# na ordem da tabela de p13:9C80
ELENCO = ["ROY CAMPBELL", "HOLLY WHITE", "GEORGE KESSLER", "PETROVICH MADNAR", "JOSEF NORDEN", "MASTER MILLER",
          "KIO MARV", "FRANK JAEGER", "NATASHA MARKOVA", "BIG BOSS", "HIND D", "METAL GEAR D", "SOLID SNAKE"]


def elenco(rom):
    def nome(n):
        r = bytearray()
        for c in n:
            if c == " ":
                r[-1] += 6
            else:
                r += bytes.fromhex(ELENCO_LETRAS[c])
        return bytes(r[:-1]) + b"\xff"

    end = 0xBCE1
    for i, n in enumerate(ELENCO + ["GREY FOX"]):
        dados = nome(n)
        rom.poe(54, end, dados)
        if i < len(ELENCO):
            rom.poe(13, 0x9C80 + 2 * i, bytes([end & 0xFF, end >> 8]))
        else:                                   # o segundo nome do 7, em p13:9B64
            rom.poe(13, 0x9B65, bytes([end & 0xFF, end >> 8]))
        end += len(dados)
    # CAST e AND (duas filas, a de cima e a de baixo) passam a ELENCO e E
    def filas(t):
        letras = [bytes.fromhex(ELENCO_LETRAS[c]) for c in t]
        return bytes(l[0] for l in letras) + bytes(l[1] for l in letras)

    rom.poe(54, end, filas("ELENCO"))
    rom.poe(13, 0x99EF, bytes([0x21, end & 0xFF, end >> 8, 0x11, 0x55, 0x68, 0x01, 0x06, 0x02]))
    end += 12
    rom.poe(54, 0xBCDB, filas("E"))
    rom.poe(13, 0x9BF6, bytes([0x11, 0x58, 0x7C, 0x01, 0x01, 0x02]))
    if end > 0xBEA0:
        raise SystemExit("nomes do elenco não cabem")
    rom.poe(13, 0x9C9A + 2 * 2 + 1, b"\x58")    # KESSLER tem uma letra a mais, à esquerda do retrato


def iguala_crc(d, alvo):
    """Escolhe os 4 últimos bytes (banco 127, sem uso) para o CRC32 dar o valor pedido.

    O core de MSX do MiSTer escolhe o mapper pelo CRC32; com o da ROM original ele
    reconhece a ROM traduzida como Konami SCC sem mudar a base de dados.
    """
    t0 = []
    for i in range(256):
        c = i
        for _ in range(8):
            c = c >> 1 ^ (0xEDB88320 if c & 1 else 0)
        t0.append(c)
    alto = {c >> 24: i for i, c in enumerate(t0)}
    c = alvo ^ 0xFFFFFFFF
    for _ in range(4):
        i = alto[c >> 24]
        c = (c ^ t0[i]) << 8 & 0xFFFFFFFF | i
    antes = zlib.crc32(d[:-4]) ^ 0xFFFFFFFF
    d[-4:] = (c ^ antes).to_bytes(4, "little")
    assert zlib.crc32(d) == alvo


def monta(jp, textos, letreiros, teste=False):
    if hashlib.sha256(jp).hexdigest() != SHA_JP:
        raise SystemExit("esta não é a ROM japonesa original esperada")
    rom = Rom(jp + b"\xff" * len(jp))
    fonte(rom)
    motor(rom)
    fixos(rom)
    prologo(rom, os.path.join(AQUI, "prologo.txt"))
    elenco(rom)
    livres, falta = [], []
    espaco, end = 64, 0x8000
    for m in MAPA["mensagens"]:
        ident = m["id"]
        esp, a = int(ident[:2]), int(ident[3:], 16)
        texto = textos.pop(ident, None)
        if texto is None:
            falta.append(ident)
            if not teste:
                continue
            texto = "".join("[%d]" % q for q in m["quem"][:1]) + "Texto " + ident
        dados = mensagem(texto, m)
        if esp == 50 and 0x9D2C <= a <= 0x9F7D and 0xFD in dados:
            raise SystemExit("a conversa do final corre sozinha e só aceita uma janela: " + ident)
        if end + len(dados) > 0xC000:
            espaco, end = espaco + 2, 0x8000
        rom.poe_par(espaco, end, dados)
        rom.poe_par(esp, a + 2, bytes([espaco, end & 0xFF, end >> 8]))
        end += len(dados)
        if esp == 50 and m["tam"] > 5:
            livres.append([a + 5, a + m["tam"]])
    if textos:
        raise SystemExit("endereços desconhecidos: " + ", ".join(textos))
    if falta and not teste:
        raise SystemExit("faltam %d mensagens: %s" % (len(falta), " ".join(falta[:20])))

    # o espaço livre não pode engolir o cabeçalho de outra mensagem
    cabecas = [int(m["id"][3:], 16) for m in MAPA["mensagens"] if m["id"].startswith("50:")]
    for v in livres:
        v[1] = min([c for c in cabecas if v[0] <= c < v[1]] + [v[1]])
    duplas = {}
    for l in MAPA["letreiros"]:
        ident = l["id"]
        texto = letreiros.pop(ident, None)
        if texto is None:
            if not teste:
                raise SystemExit("falta o letreiro " + ident)
            continue
        if l["nome"] and len(texto) > 5:
            dados = nome_estreito(rom, texto, duplas) + b"\xff"
        else:
            dados = b"\xfe".join(codifica(x) for x in texto.split("/")) + b"\xff"
        a = int(ident[3:], 16)
        if len(dados) > l["tam"]:
            if not l["ponteiros"]:
                raise SystemExit("letreiro fixo comprido demais: %s (%d > %d)" % (ident, len(dados), l["tam"]))
            vao = next((v for v in livres if v[1] - v[0] >= len(dados)), None)
            if vao is None:
                raise SystemExit("sem espaço para os letreiros")
            a = vao[0]
            vao[0] += len(dados)
            for p in l["ponteiros"]:
                rom.poe_par(50, p, bytes([a & 0xFF, a >> 8]))
        rom.poe_par(50, a, dados)
    # títulos das telas F2/F3, com posição fixa: [x][y]texto FE [x][y]texto FF
    rom.poe_par(50, 0xB4AD, bytes([0x30, 8]) + codifica("ARMAS".center(13)) + b"\xfe" +
                bytes([0x88, 0x60]) + codifica("OPÇÃO ") + b"\xff")
    rom.poe_par(50, 0xB4C6, bytes([0x20, 8]) + codifica("EQUIPAMENTOS".center(16)) + b"\xff")
    if letreiros:
        raise SystemExit("letreiros desconhecidos: " + ", ".join(letreiros))
    iguala_crc(rom.d, zlib.crc32(jp))
    return bytes(rom.d), falta, (espaco, end)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--teste"]
    if len(args) != 4:
        raise SystemExit(__doc__)
    saida, falta, fim = monta(open(args[0], "rb").read(), le_textos(args[1]), le_textos(args[2]),
                              "--teste" in sys.argv)
    open(args[3], "wb").write(saida)
    print("gravado %s, %d mensagens sem tradução, textos até p%d:%04X" % (args[3], len(falta), *fim))
