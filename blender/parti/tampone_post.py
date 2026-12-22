"""Tampone di fine corsa posteriore, in poliuretano. z=0 = faccia alta contro la scocca, il tampone va verso -Z."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import estruso, grana, materiale, rifinisci, chiudi, sottrai, tornito, uv_cubica, vesti  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "tampone_post"


def crea(variante="nuovo"):
    q = quote(ID)
    ri, ra, rb, n = q["diametro_foro"] / 2, q["diametro_alto"] / 2, q["diametro_basso"] / 2, q["lunghezza"]
    ogg = tornito(ID, [(ri, 0), (ra - 1.5, 0), (ra, -1.5), (ra, -22), (ra - 9, -28), (ra - 9, -33), (rb, -39), (rb, -55), (rb - 8, -61), (rb - 8, -66), (rb - 1, -72), (rb - 1, -86), (rb - 6, -98), (rb - 13, -n), (ri, -n)], 96)
    vecchio = variante == "sbriciolato"
    if vecchio:
        for i in range(9):
            a, r = 2.4 * i, 15 + 4 * (i % 3)
            sottrai(ogg, estruso("morso", [(r * math.cos(a) + 9 * math.cos(b), r * math.sin(a) + 9 * math.sin(b)) for b in (0.3 + 0.9 * k for k in range(7))], -n - 5, -n + 14 + 5 * (i % 4)))
    uv_cubica(ogg, 30)
    chiaro, scuro = ((0.62, 0.60, 0.50), (0.55, 0.53, 0.43)) if not vecchio else ((0.36, 0.30, 0.20), (0.27, 0.22, 0.14))
    vesti(ogg, materiale("poliuretano", chiaro, 0, 0.9, immagine=grana("t_tampone_post", scuro, 0.2, 521)))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    genera(ID, crea)
