"""Staffa che regge la boccola dell'assale sotto la scocca. Nasce in sede: stessa origine dell'assale."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import cilindro, fondi, sottrai  # noqa: E402
from assale import gira  # noqa: E402
from minuteria import fascia, finisci, genera, quote  # noqa: E402
from shapely.geometry import Point, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ID = "staffa_assale_post"


def fori(q):
    """(lungo l'asse della boccola, in avanti)"""
    m = q["interasse_viti"] / 2
    return ((-m, -30.0), (m, -30.0), (0.0, 62.0))


def crea(variante="nuova"):
    q = quote(ID)
    s, m, h = q["spessore"], q["luce"] / 2 + 0.05, -q["altezza"]
    piano = unary_union([Point(v, u).buffer(14, 24) for u, v in fori(q)]).convex_hull
    ogg = fascia(piano, "x", h, h + s)
    guancia = unary_union([Point(0, 0).buffer(22, 32), box(h + 0.5, -32, h + s, 32)]).convex_hull
    from comune import estruso
    for a in (m, -m - s):
        fondi(ogg, estruso("guancia", list(guancia.simplify(0.05).exterior.coords)[:-1], a, a + s, 0.4))
    sottrai(ogg, cilindro((0, 0, -60), (0, 0, 60), 6.2, 48, 0.1))
    for u, v in fori(q):
        sottrai(ogg, cilindro((h - 5, v, u), (h + s + 5, v, u), 5.6, 40, 0.1))
    return finisci(gira(ogg), ((0.03, 0.031, 0.034), 0.1, 0.45), "vernice")


if __name__ == "__main__":
    genera(ID, crea)
