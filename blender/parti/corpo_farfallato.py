"""Corpo farfallato motorizzato, quasi chiuso come al minimo, in piedi sul polmone. Si disegna coricato e alla fine si raddrizza. Assi del motore."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import DX, GETTO, IND, LAVORATO, N74_CORICATO as N74, P, POLMONE, SU, Vector, cil, dipingi, fondi, giro, meno, pezzo, raddrizza_pezzo, scatola  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "corpo_farfallato"


def crea(variante="nuovo"):
    q = quote(ID)
    r, n = q["diametro_farfalla"] / 2, q["lunghezza"]
    o = giro([(r, -112.05), (40, -112.05), (40, -118), (r + 6, -121), (r + 6, -112 - n + 6), (r + 8, -112 - n), (r, -112 - n)], POLMONE, DX, 64)
    corpo = scatola(-POLMONE.x + r + 2, -POLMONE.x + r + 32, -150, -124, POLMONE.z - 24, POLMONE.z + 28, 3)
    fondi(o, corpo)
    meno(o, [cil(POLMONE, DX, -200, -100, r, 64, 0.1), cil(P(-POLMONE.x - 26, -136, POLMONE.z), SU, 0, 52, 4.03, 24, 0.1)])
    # Camera del minimo: l'aria gira attorno alla farfalla per due canali, la punta dell'attuatore li strozza.
    fondo = -POLMONE.x + 5
    meno(o, [cil(N74, IND, -17, 3, 6.25, 40, 0.1)] + [cil(P(fondo, N74.y + d, N74.z - 14), SU, 0, -N74.x - fondo, 2.5, 24, 0.1) for d in (-5.5, 5.5)])
    # Farfalla inclinata di 8 gradi attorno al suo alberino verticale.
    a = math.radians(8)
    d = Vector((0, math.cos(a), math.sin(a)))
    C = P(-POLMONE.x, -136, POLMONE.z)
    farfalla = cil(C, d, -1.0, 1.0, r - 0.35, 64, 0.2)
    fondi(farfalla, cil(P(-POLMONE.x - 25, -136, POLMONE.z), SU, 0, 50, 3.9, 24, 0.2))
    nero = ((0.03, 0.025, 0.02), 0.0, 0.85)
    dentro = lambda c, nn: math.hypot(c[0] + POLMONE.x, c[2] - POLMONE.z) < r + 0.1  # noqa: E731
    dipingi(o, "alluminio", GETTO, *([("morchia", nero, dentro)] if variante != "nuovo" else []))
    for x in (o, farfalla):
        raddrizza_pezzo(x)
    return pezzo(ID, [(o,), (farfalla, "farfalla", LAVORATO if variante == "nuovo" else nero)])


if __name__ == "__main__":
    genera(ID, crea)
