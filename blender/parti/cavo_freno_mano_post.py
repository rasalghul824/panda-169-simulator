"""Estremita' del cavo del freno a mano: occhiello sulla leva, molla e guaina che attraversa il piatto.

Origine: asse ruota, faccia del mozzo su cui appoggia il tamburo. +Z = ruota, -X = alto, +Y = avanti.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, cilindro, fondi, materiale, rifinisci, sottrai, unisci, vesti  # noqa: E402
from minuteria import ZINCO, genera, quote, tubo3d  # noqa: E402

ID = "cavo_freno_mano_post"
LEVA = (42.0, -50.0)  # x (basso), avanti
Z = -42.0
FORO = (50.0, 36.0)   # nel piatto


def linea():
    """Asse della fune: dritta dietro le ganasce, poi piega e attraversa il piatto."""
    p = [(LEVA[0], LEVA[1] + 5, Z), (43.5, -20, Z), (45.5, 10, Z)]
    p += [(46.2 + 0.4 * i, 14 + 2.6 * i, Z - 0.16 * i * i) for i in range(1, 8)]
    x, y, z = p[-1]
    return p + [(x + 0.35 * i, y + 2.9 * i, z - 2.6 * i) for i in range(1, 9)]


def crea(variante="nuovo"):
    q = quote(ID)
    asse = linea()
    fune = tubo3d("fune", asse, q["diametro_fune"] / 2, 12)
    occhio = cilindro((LEVA[0], LEVA[1], -46), (LEVA[0], LEVA[1], -35.1), 5.2, 40, 0.5)
    fondi(occhio, cilindro((LEVA[0], LEVA[1], -36), (LEVA[0], LEVA[1], -30.9), 3.0, 32, 0.3))
    fondi(occhio, cilindro((LEVA[0], LEVA[1], Z), (LEVA[0] + 0.5, LEVA[1] + 12, Z), 3.4, 32, 0.5))
    sottrai(occhio, cilindro((LEVA[0], LEVA[1] + 4.9, Z), (LEVA[0] + 1.2, LEVA[1] + 24, Z), q["diametro_fune"] / 2 + 0.05, 24, 0.05))
    r, giri = q["diametro_molla"] / 2 - 0.5, 26
    y0, y1 = LEVA[1] + 13, 9
    k = giri * 16
    molla = tubo3d("molla", [(42.3 + 0.0545 * (y0 + (y1 - y0) * i / k + 45) + r * math.cos(math.pi * i / 8), y0 + (y1 - y0) * i / k, Z + r * math.sin(math.pi * i / 8)) for i in range(k + 1)], 0.5, 8)
    fine = asse[-7:]
    guaina = tubo3d("guaina", [(*p[:2], p[2]) for p in fine] + [tuple(2 * a - b for a, b in zip(fine[-1], fine[-2]))], q["diametro_guaina"] / 2, 24)
    sottrai(guaina, tubo3d("anima", asse + [tuple(3 * a - 2 * b for a, b in zip(asse[-1], asse[-2]))], q["diametro_fune"] / 2 + 0.05, 16))
    pezzi = [(fune, materiale("fune", (0.45, 0.45, 0.46), 1.0, 0.45)), (occhio, materiale("zinco", *ZINCO)), (molla, materiale("molla", (0.4, 0.4, 0.41), 1.0, 0.35)), (guaina, materiale("gomma", (0.025, 0.025, 0.027), 0, 0.6))]
    for o, m in pezzi:
        vesti(o, m)
        chiudi(o)
    ogg = unisci([o for o, _ in pezzi], ID)
    rifinisci(ogg, 35)
    return ogg

if __name__ == "__main__":
    genera(ID, crea)
