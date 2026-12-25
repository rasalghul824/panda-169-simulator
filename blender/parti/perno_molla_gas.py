"""Perno a sfera della molla a gas. z=0 = piano d'appoggio, filetto verso -Z, sfera verso +Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import math  # noqa: E402

from comune import arco, fondi, tornito  # noqa: E402
from minuteria import ZINCO, esagono, finisci, gambo, genera, quote  # noqa: E402

ID = "perno_molla_gas"


def crea(variante="nuovo"):
    q = quote(ID)
    r, s, h = q["diametro_filetto"] / 2, q["diametro_sfera"] / 2, q["altezza_sfera"]
    collo = 3.0
    a = math.degrees(math.asin(-math.sqrt(s * s - collo * collo) / s))
    sfera = arco(0, h, s, a, 90, 20)[:-1] + [(0, h + s)]
    if variante != "nuovo":                         # appiattita da un lato e in cima
        sfera = [(x, min(z, h + 0.72 * s)) for x, z in arco(0, h, s, a, 46, 14)] + [(0, h + 0.72 * s)]
    o = tornito(ID, [(0, -q["lunghezza"]), *gambo(r, q["passo_filetto"], q["lunghezza"])[:-1], (r - 0.8, 0), (7.5, 0), (7.5, 1.5), (collo, 1.5), *sfera], 48)
    fondi(o, esagono(q["chiave"], 1.2, 6.0))
    return finisci(o, ZINCO)

if __name__ == "__main__":
    genera(ID, crea)
