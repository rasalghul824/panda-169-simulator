"""Supporto motore destro: braccio sul basamento e boccola di gomma. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, GETTO, GOMMA, IND, P, Point, VITI_SUPPORTO, anello, box, cil, fondi, meno, parete, passante, pezzo, sottrai, unary_union  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "supporto_motore"


def crea(variante="nuovo"):
    q = quote(ID)
    r, s, C = q["diametro_gomma"] / 2, q["spessore_staffa"], (292.0, 150.0)  # (y, su)
    piastra_ = unary_union([Point(y, u).buffer(12, 24) for u, y in VITI_SUPPORTO]).convex_hull.intersection(box(80, 60, 167.9, 260))
    braccio = unary_union([Point(156, 144).buffer(26), Point(*C).buffer(30)]).convex_hull.difference(box(0, 0, 100, 400))
    o = parete(piastra_.union(braccio), 63.05, 63.0 + s, 0.8)
    asse = P(C[1], C[0], 0)
    fondi(o, cil(asse, IND, 50, 90, r + 6, 64, 1.0))
    meno(o, [cil(asse, IND, 40, 100, r + 0.03, 64, 0.1)] + [passante(P(u, y, 75), IND, 4.3, -10, 30) for u, y in VITI_SUPPORTO] + [cil(P(u, y, 75), IND, 0, 30, 9.5, 32, 0.1) for u, y in VITI_SUPPORTO])
    gomma = cil(asse, IND, 51, 89, r, 64, 1.5)
    meno(gomma, [cil(asse, IND, 40, 100, 11.03, 48, 0.1)] + [parete(Point(C[0] + 20.5 * v, C[1]).buffer(4).union(Point(C[0] + 19 * v, C[1] + 9).buffer(3)).convex_hull, 40, 100, 0) for v in (-1, 1)])
    if variante != "nuovo":
        sottrai(gomma, parete([(C[0] - 25, C[1] - 13), (C[0] + 26, C[1] - 16), (C[0] + 25, C[1] - 18.5), (C[0] - 24, C[1] - 15.5)], 40, 100, 0))
    nucleo = anello(asse, IND, 46, 94, 6.2, 11, 48)
    return pezzo(ID, [(o, "alluminio", GETTO), (gomma, "gomma", GOMMA), (nucleo, "nucleo", ACCIAIO_SCURO)])


if __name__ == "__main__":
    genera(ID, crea)
