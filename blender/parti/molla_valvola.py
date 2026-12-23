"""Molla elicoidale con i capi chiusi. Origine sull'appoggio in testata."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import P, pezzo, tubo  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "molla_valvola"


def crea(variante="nuova"):
    q = quote(ID)
    r, f, h, n = (q["diametro_esterno"] - q["filo"]) / 2, q["filo"], q["lunghezza_montata"], q["spire"]
    utile = h - f - 0.04
    punti = []
    for k in range(int(24 * n) + 1):
        g = k / 24
        t = g / n
        # Le spire alle estremita' sono vicine, quelle in mezzo larghe.
        z = utile * (3 * t * t - 2 * t ** 3) * 0.5 + utile * t * 0.5
        punti.append(P(f / 2 + 0.02 + z, r * math.cos(2 * math.pi * g), r * math.sin(2 * math.pi * g)))
    o = tubo(punti, f / 2, 12)
    return pezzo(ID, [(o, "acciaio", ((0.20, 0.21, 0.24), 1.0, 0.35))], 60)


if __name__ == "__main__":
    genera(ID, crea)
