"""Fermo della ganascia anteriore: perno dal piatto, molla e piattello. L'altro e' lo stesso, 144 mm piu' indietro.

Origine: asse ruota, faccia del mozzo su cui appoggia il tamburo. +Z = ruota, -X = alto, +Y = avanti.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, estruso, fondi, materiale, posa, rettangolo, rifinisci, tornito, unisci, vesti  # noqa: E402
from minuteria import ZINCO, genera, quote, tubo3d  # noqa: E402

ID = "fermo_ganascia_post"
Y = 72.0
ANIMA = -25.5   # faccia della ganascia verso la ruota
CIMA = -13.6
DIETRO = -51.5


def crea(variante="nuovo"):
    q = quote(ID)
    r, rp, f, n = q["diametro_perno"] / 2, q["diametro_piattello"] / 2, q["diametro_filo"] / 2, int(q["spire"])
    perno = tornito("perno", [(0, DIETRO - 1.8), (4.5, DIETRO - 1.8), (5, DIETRO - 1.3), (5, DIETRO - 0.03), (r, DIETRO - 0.03), (r, CIMA), (0, CIMA)], 32)
    fondi(perno, estruso("lama", rettangolo(-3.2, 3.2, -r + 0.3, r - 0.3), CIMA - 2, CIMA, 0.2))
    piatto = tornito("piattello", [(r + 0.3, CIMA - 3.2), (rp - 2, CIMA - 3.2), (rp - 1, CIMA - 1.2), (rp, CIMA - 1.2), (rp, CIMA - 0.2), (rp - 1.8, CIMA - 0.2), (rp - 2.8, CIMA - 2.1), (r + 0.3, CIMA - 2.1)], 48)
    z0, z1, k = ANIMA + f + 0.03, CIMA - 3.2 - f - 0.03, n * 20
    molla = tubo3d("molla", [((5.6 - 0.6 * i / k) * math.cos(2 * math.pi * i / 20), (5.6 - 0.6 * i / k) * math.sin(2 * math.pi * i / 20), z0 + (z1 - z0) * i / k) for i in range(k + 1)], f, 10)
    pezzi = [(perno, materiale("perno", (0.45, 0.45, 0.46), 1.0, 0.4)), (piatto, materiale("zinco", *ZINCO)), (molla, materiale("molla", (0.35, 0.35, 0.36), 1.0, 0.35))]
    for o, m in pezzi:
        posa(o, (0, Y, 0))
        vesti(o, m)
        chiudi(o)
    ogg = unisci([o for o, _ in pezzi], ID)
    rifinisci(ogg, 35)
    return ogg

if __name__ == "__main__":
    genera(ID, crea)
