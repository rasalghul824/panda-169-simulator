"""Attrezzi da cavi: tronchesina, spelafili, crimpatrice, saldatore, pistola ad aria calda, scatola dei giunti.

Li chiama blender/attrezzi.py. Pinze: la bocca nell'origine, i manici verso +x, spessore in z, coricate sul piano. Forme usuali, misure stimate.
"""
import math

from comune import cilindro, estruso, posa, rettangolo, sottrai, tornito
from mathutils import Euler

import strumenti as S  # noqa: E402

m = cil = scatola = girato = None


def usa(*mattoni):
    global m, cil, scatola, girato
    m, cil, scatola, girato = mattoni


def _manici(x0, x1, apri, colore, z=7, grosso=7.5):
    """Due manici curvi rivestiti, con lo scivolo per le dita."""
    out = []
    for s in (-1, 1):
        p = [(x0 - 6, s * 6, z), (x0 + 12, s * 9, z), (x0 + 34, s * (12 + apri), z), ((x0 + x1) / 2, s * (17 + apri * 1.4), z), (x1 - 14, s * (15 + apri * 1.6), z), (x1, s * (12 + apri * 1.6), z)]
        out.append(m(S.tubo(S.liscia(p, 8), [4.6, 4.8, 4.6, 4.4, 4.2], 20, 0.8), "acciaio", 50))
        out.append(m(S.tubo(S.liscia([(x0 + 16, s * (9.4 + apri * 0.2), z)] + p[2:] + [(x1 + 5, s * (11 + apri * 1.6), z)], 8), [5.2, grosso + 1.4, grosso, grosso + 0.6, grosso, grosso, 4], 28, 0.85), colore, 50))
    return out


def tronchesina():
    """Tronchese a filo: taglienti sottili e piatti, perno, molla, manici rossi."""
    out = []
    for s in (-1, 1):
        g = estruso("tagliente", S.stondato(-3, 26, *sorted((0.15 * s, 12 * s)), 4), 2.5, 11.5, 1.4)
        sottrai(g, posa(estruso("bisello", [(-8, 0), (22, 0), (22, 7 * s), (-8, 7 * s)], 0, 10), (0, 0, 9), Euler((math.radians(28 * s), 0, 0))))
        out.append(m(g, "acciaio", 25))
    return out + [girato([(0, 1), (7, 1), (8, 2.2), (8, 11.8), (7, 13), (0, 13)], "acciaio", 40, (26, 0, 0)), cil((26, 0, 12.8), (26, 0, 14), 3, "nero")] + _manici(32, 128, 3, "rosso") + [m(S.tubo(S.liscia([(38, -8, 7), (52, 0, 7), (38, 8, 7)], 8), [1.0, 1.0], 10), "acciaio")]


def spelafili():
    """Spelafili: due lame con le tacche per ogni sezione, corpo largo, molla."""
    out = []
    for s in (-1, 1):
        g = estruso("lama", S.stondato(-12, 58, *sorted((0.1 * s, 15 * s)), 4), 4 if s > 0 else 7, 7 if s > 0 else 10, 0.5)
        for k, r in enumerate((0.6, 0.8, 1.1, 1.5, 1.9)):
            sottrai(g, cilindro((-4 + k * 10, 0, -5), (-4 + k * 10, 0, 20), r, 20, 0))
        out.append(m(g, "acciaio", 25))
    return out + [girato([(0, 2), (7.5, 2), (8.5, 3), (8.5, 11), (7.5, 12), (0, 12)], "acciaio", 40, (56, 0, 0)), cil((56, 0, 12), (56, 0, 13.4), 3.4, "nero")] + _manici(62, 168, 4, "giallo") + [scatola(64, 70, -7, 7, 5, 9, "acciaio", 0.8)]


def crimpatrice():
    """Pinza a cricchetto per giunti preisolati: testa a piastre, tre sedi con i punti rosso, blu e giallo, settore dentato."""
    out = []
    for s in (-1, 1):
        g = estruso("ganascia", S.stondato(-14, 36, *sorted((0.4 * s, 17 * s)), 5), 3, 19, 1.4)
        for x, r in ((-6, 1.9), (6, 2.5), (20, 3.3)):
            sottrai(g, posa(cilindro((0, 0, -5), (0, 0, 40), r, 24, 0), (x, 0, 0)))
        out.append(m(g, "acciaio", 25))
    for z in (0, 19):
        p = estruso("piastra", [(-10, 15), (30, 20), (58, 22), (84, 14), (84, -14), (58, -22), (30, -20), (-10, -15), (-12, -9), (30, -7), (34, 0), (30, 7), (-12, 9)], z, z + 3.4, 0.7)
        out.append(m(p, "nero"))
    for x, y in ((40, 14), (40, -14), (72, 0)):
        out += [cil((x, y, -1.6), (x, y, 24), 4, "acciaio"), cil((x, y, 23.6), (x, y, 24.8), 2.2, "nero")]
    for x, c in ((-6, "rosso"), (6, "blu"), (20, "giallo")):
        out.append(cil((x, 12.6, 22), (x, 12.6, 23.2), 1.9, c))
    settore = [(86, -8), (92, -9)] + [(92 + 2.2 * (k % 2), -8 + k * 1.6) for k in range(11)] + [(86, 9)]
    out.append(m(estruso("settore", settore, 8, 14, 0.4), "acciaio"))
    for s in (-1, 1):
        p = S.liscia([(70, s * 6, 11), (92, s * 13, 11), (130, s * 24, 11), (180, s * 27, 11), (224, s * 22, 11)], 8)
        out.append(m(S.tubo(p, [8, 8, 7, 7], 20, 0.9), "nero", 50))
        q = S.liscia([(102, s * 16.4, 11), (130, s * 24, 11), (180, s * 27, 11), (224, s * 22, 11), (232, s * 21, 11)], 8)
        out.append(m(S.tubo(q, [8, 12.5, 11, 12, 11, 6], 28, 0.85), "blu", 50))
    return out


def saldatore():
    """Saldatore a penna: punta conica stagnata, canna, impugnatura con la gomma, filo."""
    z = 12
    ax = lambda prof, colore, seg=40: girato(prof, colore, seg, (0, 0, z), (0, 90, 0))
    return [ax([(0, 0), (0.7, 0), (3.2, 16), (3.2, 30), (0, 30)], "acciaio"), ax([(0, 28), (5.6, 28), (6, 30), (6, 92), (5, 94), (0, 94)], "acciaio"), ax([(6, 40), (6.5, 40), (6.5, 43), (6, 43)], "acciaio"), ax([(0, 92), (11, 92), (12, 95), (12, 100), (8.6, 106), (0, 106)], "nero"),
            m(S.tubo([(x, 0, z) for x in (104, 110, 122, 150, 160)], [8.2, 11.4, 10, 10.8, 10], 48, 1, 10, 0.08), "gomma", 40), ax([(0, 158), (10.4, 158), (10.8, 180), (9, 214), (5, 222), (0, 222)], "blu"),
            m(S.tubo(S.liscia([(218, 0, z), (250, 0, 8), (284, 22, 4), (270, 60, 4), (210, 66, 4), (176, 44, 4), (206, 26, 4)], 9), [3, 2.6, 2.6], 14), "gomma", 60)]


def pistola_calda():
    """Pistola ad aria calda: canna d'acciaio, corpo con le feritoie, impugnatura, interruttore. Bocca nell'origine, soffia verso -x."""
    z = 34
    corpo = girato([(0, 62), (20, 62), (31, 72), (34, 84), (34, 160), (30, 176), (18, 184), (0, 184)], "rosso", 56, (0, 0, z), (0, 90, 0))
    out = [girato([(14.5, 0), (17, 0), (17, 40), (19, 42), (19, 66), (14.5, 66)], "acciaio", 48, (0, 0, z), (0, 90, 0)), girato([(16.8, 30), (18.4, 31), (18.4, 34), (16.8, 35)], "acciaio", 48, (0, 0, z), (0, 90, 0)), girato([(0, 20), (14.6, 20), (14.6, 22), (0, 22)], "nero", 40, (0, 0, z), (0, 90, 0)), corpo]
    for s in (-1, 1):
        for k in range(6):
            out.append(m(posa(estruso("feritoia", S.stondato(140 + k * 5, 142.4 + k * 5, -11, 11, 1.1, 3), 0, 1.4), (0, 0, z + s * 33.2 - (1.4 if s < 0 else 0))), "nero"))
    d = [(112, 24, z), (118, 50, z), (128, 90, z), (138, 128, z), (142, 142, z)]
    out += [m(S.tubo(S.liscia([(x, -y, q) for x, y, q in d], 8), [21, 17.5, 18.5, 19, 20, 17], 40, 0.85), "rosso", 45), m(S.tubo(S.liscia([(x + 3, -y, q) for x, y, q in d[1:4]], 8), [15, 18.6, 19.4, 19.6, 16], 40, 0.86, 12, 0.05), "gomma", 45),
            m(estruso("tasto", S.stondato(92, 102, -76, -48, 4), z - 7, z + 7, 2), "nero"), m(S.tubo(S.liscia([(142, -140, z), (150, -160, 24), (176, -176, 6), (230, -170, 4), (262, -130, 4)], 9), [4.2, 3.6, 3.4], 14), "gomma", 60)]
    return out


def giunti():
    """Scatola a scomparti: giunti rossi, blu e gialli, guaina termorestringente."""
    b = estruso("scatola", S.stondato(-70, 70, -45, 45, 6), 0, 24, 1.2)
    out = []
    for x0, x1, y0, y1 in ((-66, -24, -41, 41), (-21, 21, -41, 41), (24, 66, -41, 41)):
        sottrai(b, estruso("vano", S.stondato(x0, x1, y0, y1, 3), 2, 40))
    out.append(m(b, "trasparente"))
    for k, (x, c, r) in enumerate(((-45, "rosso", 2.3), (0, "blu", 2.7), (45, "giallo", 3.4))):
        for i in range(9):
            y = -34 + i * 8.4
            a = 0.35 * math.sin(i * 2.3 + k)
            dx, dy = 12.5 * math.cos(a), 12.5 * math.sin(a) * 0.4
            z = 3 + r + (r * 1.7 if i % 2 else 0)
            out += [cil((x - dx, y - dy, z), (x + dx, y + dy, z), r, c, 16), cil((x - dx * 1.02, y - dy * 1.02, z), (x + dx * 1.02, y + dy * 1.02, z), r * 0.55, "acciaio", 12)]
    return out
