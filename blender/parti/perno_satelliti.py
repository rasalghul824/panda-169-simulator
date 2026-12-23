"""Perno dei satelliti, verticale a riposo. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import CENTRO_DIFF, DIFF, GIU, LAVORATO, P, SU, cil, dipingi, genera, pezzo, quote  # noqa: E402

ID = "perno_satelliti"


def crea(variante="nuovo"):
    q = quote(ID)
    o = cil(P(DIFF[0], -CENTRO_DIFF, DIFF[1]), SU, -q["lunghezza"] / 2, q["lunghezza"] / 2, q["diametro"] / 2, 64, 1.0)
    segni = lambda c, n: variante != "nuovo" and 15 < abs(c[0] - DIFF[0]) < 38  # noqa: E731
    if variante != "nuovo":
        from cambio import giro, sottrai
        for v in (SU, GIU):
            sottrai(o, giro([(7.6, 17), (12, 17), (12, 36), (7.6, 36)], P(DIFF[0], -CENTRO_DIFF, DIFF[1]), v, 64))
    dipingi(o, "acciaio", LAVORATO, ("segni", ((0.45, 0.28, 0.14), 1.0, 0.55), segni))
    return pezzo(ID, [(o,)])


if __name__ == "__main__":
    genera(ID, crea)
