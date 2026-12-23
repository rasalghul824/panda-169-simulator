"""Cuffia a soffietto della scatola sterzo, con le due fascette. z=0 = bordo largo, +Z verso la ruota.

Nel gioco si piega con due ossa: un capo sulla scatola, l'altro sul tirante.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import finito  # noqa: E402
from comune import crepe, estruso, materiale, posa, sottrai, tornito  # noqa: E402
from minuteria import ZINCO, genera, quote  # noqa: E402
from mathutils import Euler  # noqa: E402

ID = "cuffia_sterzo_ant"
S = 1.5


def crea(variante="nuova"):
    q = quote(ID)
    L, r0, r1, n = q["lunghezza"], q["diametro_interno_scatola"] / 2, q["diametro_interno_tirante"] / 2 + 0.05, int(q["pieghe"])
    fuori = [(r0 + S + 0.6, 0), (r0 + S + 0.6, 2), (r0 + S, 2.4), (r0 + S, 9.6), (r0 + S + 0.6, 10), (r0 + S, 13)]
    dentro = [(r0, 0), (r0, 13)]
    a, z = 15.0, L - 24.0
    for i in range(n):
        t = i / (n - 1)
        cima, fondo = r0 + 3.0 - 6.5 * t, r0 - 3.8 - 4.6 * t
        p = (z - a) / n
        fuori += [(cima, a + (i + 0.40) * p), (cima, a + (i + 0.55) * p), (fondo, a + (i + 0.95) * p)]
        dentro += [(cima - S, a + (i + 0.40) * p), (cima - S, a + (i + 0.55) * p), (fondo - S, a + (i + 0.95) * p)]
    fuori += [(r1 + 5, L - 16), (r1 + S + 0.4, L - 12), (r1 + S + 0.4, L)]
    dentro += [(r1 + 3, L - 17), (r1, L - 12), (r1, L)]
    soffietto = tornito("soffietto", fuori + dentro[::-1], 64)
    vecchia = variante != "nuova"
    if vecchia:
        for zt, g in ((70, 0.3), (92, -0.2)):
            sottrai(soffietto, posa(estruso("strappo", [(-13, -2), (0, -0.6), (12, -3), (14, 2), (1, 1.4), (-12, 3)], 0, 60), (0, 0, zt), Euler((math.pi / 2, g, 0))))
        col, nor = crepe("t_cuffia_sterzo", 71)
        gomma = materiale("soffietto", (0.05, 0.05, 0.05), 0, 0.9, nor, col)
    else:
        gomma = ((0.022, 0.022, 0.024), 0, 0.6)
    ro = r0 + S + 0.05
    grande = tornito("fascetta", [(ro, 3), (ro + 0.8, 3), (ro + 0.8, 9), (ro, 9)], 64)
    rp = r1 + S + 0.45
    piccola = tornito("fascetta", [(rp, L - 9), (rp + 1.4, L - 9), (rp + 1.4, L - 4.5), (rp, L - 4.5)], 48)
    return finito(ID, [(soffietto, "soffietto", gomma), (grande, "fascetta_scatola", ZINCO), (piccola, "fascetta_tirante", ((0.8, 0.8, 0.78), 0, 0.5))], 40)


if __name__ == "__main__":
    genera(ID, crea)
