"""Leva della retro: rovescia e moltiplica la corsa dell'asta. In sede a riposo. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import ACCIAIO_SCURO, FULCRO, LineString, P, Point, QL, RINVIO, SU, cil, fondi, genera, math, pezzo, piastra_su, sottrai  # noqa: E402

ID = "leva_retro"


def crea(variante="nuova"):
    (z0, s0), a, l = FULCRO, QL["braccio_asta"], QL["braccio_ingranaggio"]
    f = math.asin(4.0 / a)
    pa, pr = (z0 + a * math.cos(f), s0 - a * math.sin(f)), (z0 - l * math.cos(f), s0 + l * math.sin(f))
    sagoma = Point(z0, s0).buffer(9, 24).union(LineString([pa, (z0, s0)]).buffer(5)).union(Point(z0, s0).buffer(6, 24).union(Point(*pr).buffer(2.6, 24)).convex_hull)
    o = piastra_su(sagoma, 59.0, 65.0)
    for (z, s), r, giu in ((pa, 3.0, 44.6), (pr, 2.6, RINVIO[0] + 12.7)):
        fondi(o, cil(P(0, -s, z), SU, giu, 62.0, r, 32, 0.4))
    sottrai(o, cil(P(0, -s0, z0), SU, 50, 75, 4.55, 32, 0.1))
    return pezzo(ID, [(o, "acciaio", ACCIAIO_SCURO)])


if __name__ == "__main__":
    genera(ID, crea)
