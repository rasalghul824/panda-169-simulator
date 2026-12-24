"""Bocchetta tonda e girevole. z=0 = faccia che appoggia sulla plancia, +Z = verso chi guida."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from plancia import GRIGIO_PLANCIA, NERO_PLANCIA, finito, fondi, genera, quote  # noqa: E402
from comune import chiudi, cilindro, interseca, sottrai, tornito  # noqa: E402
from comune import estruso, posa  # noqa: E402
from mathutils import Euler  # noqa: E402

ID = "bocchetta_plancia"


def crea(variante="buona"):
    r = quote(ID)["diametro"] / 2
    ghiera = tornito("ghiera", [(r - 8.5, -14), (r - 6, -15), (r - 5.4, -15), (r - 5.4, 0), (r, 0), (r, 1.6), (r - 1.4, 3), (r - 8.5, 3), (r - 8.5, -11), (r - 11, -11.4), (r - 11, -14)], 96)
    e = r - 8.9
    griglia = tornito("griglia", [(e - 2.4, -10.6), (e, -10.6), (e, 2.2), (e - 2.4, 2.2)], 96)
    barre = []
    for k, d in enumerate((-24.0, -12.0, 0.0, 12.0, 24.0)):
        if variante != "buona" and k in (1, 3):
            continue
        m = math.sqrt((e - 1.2) ** 2 - (abs(d) + 3.0) ** 2)
        lama = estruso("lama", [(-m, -5.5), (m, -5.5), (m, 5.5), (-m, 5.5)], -0.8, 0.8, 0.2)
        barre.append(posa(lama, (0, d, -4.2), Euler((math.radians(62), 0, 0)).to_quaternion()))
    barre.append(estruso("costa", [(-1.1, -e + 1.2), (1.1, -e + 1.2), (1.1, e - 1.2), (-1.1, e - 1.2)], -9.6, -7.2, 0.2))
    barre.append(cilindro((0, 0, -9), (0, 0, 1.6), 5.0, 32, 0.5))
    for o in barre:
        fondi(griglia, o)
    return finito(ID, [(ghiera, "ghiera", NERO_PLANCIA), (griglia, "alette", GRIGIO_PLANCIA)])


if __name__ == "__main__":
    genera(ID, crea)
