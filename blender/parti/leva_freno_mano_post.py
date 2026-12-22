"""Leva del freno a mano, dietro la ganascia posteriore: perno in alto, cavo in basso.

Origine: asse ruota, faccia del mozzo su cui appoggia il tamburo. +Z = ruota, -X = alto, +Y = avanti.
"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import cilindro, estruso, fondi, sottrai  # noqa: E402
from minuteria import ZINCO, finisci, genera, quote  # noqa: E402
from shapely.geometry import Point, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ID = "leva_freno_mano_post"
FACCIA = -31.0   # lato verso l'anima della ganascia
PERNO = (54.0, -51.0)   # altezza, avanti
CAVO = (-42.0, -50.0)


def crea(variante="nuova"):
    q = quote(ID)
    z0 = FACCIA - q["spessore"]
    tappe = [(PERNO[0], PERNO[1], 8), (40, -56.0, 7.4), (18, -60.5, 6.2), (0, -61, 6), (-20, -58, 6), (CAVO[0], CAVO[1], 7)]
    forma = unary_union([unary_union([Point(-u, y).buffer(r, 20), Point(-v, w).buffer(s, 20)]).convex_hull for (u, y, r), (v, w, s) in zip(tappe, tappe[1:])])
    forma = forma.difference(box(-47.4, -47.98, -38.6, 0))  # tacca del puntone
    ogg = estruso(ID, list(forma.exterior.coords)[:-1], z0, FACCIA, 0.4)
    fondi(ogg, cilindro((-PERNO[0], PERNO[1], z0 - 1), (-PERNO[0], PERNO[1], -22.5), q["diametro_perno"] / 2, 40, 0.4))
    fondi(ogg, cilindro((-PERNO[0], PERNO[1], -25.35), (-PERNO[0], PERNO[1], -23.8), 6.2, 40, 0.3))  # anello di fermo
    sottrai(ogg, cilindro((-CAVO[0], CAVO[1], -60), (-CAVO[0], CAVO[1], 0), 3.2, 32, 0.1))
    return finisci(ogg, ZINCO)

if __name__ == "__main__":
    genera(ID, crea)
