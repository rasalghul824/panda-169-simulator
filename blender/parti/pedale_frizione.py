"""Pedale della frizione col suo supporto sulla paratia. Il gancio sta sopra il perno: premendo va indietro e tira il cavo. In sede, a riposo."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comandi import ACCIAIO, DIETRO, DX, ENTRATA, GANCIO, GOMMA, PARATIA, PERNO_PEDALE, PIEDE, ZINCO, asta, blocco, finito, genera, meno, piastra, quote, somma  # noqa: E402
from mathutils import Vector  # noqa: E402
from shapely.geometry import LineString, Point  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ID = "pedale_frizione"


def crea(variante="nuovo"):
    q, p = quote(ID), PERNO_PEDALE
    s, pr = q["spessore"], q["diametro_perno"] / 2
    d = lambda v: (v.x - p.x, v.z - p.z)  # noqa: E731
    g, f = d(GANCIO), d(PIEDE)
    # Di fianco: u = in basso, v = indietro. In mezzo passa sotto il motore del servosterzo, poi si piega verso il piede.
    linea = LineString([g, (0, 0), (150, 2), (230, 14), (f[0] - 60, f[1] - 3), (f[0] - 6, f[1])]).buffer(12, 16)
    forma = unary_union([linea, Point(0, 0).buffer(18, 32)]).buffer(-3).buffer(3)
    lama = piastra(list(forma.exterior.coords)[:-1], (p.x, p.y + s / 2, p.z), (1, 0, 0), (0, 0, 1), s, 0.8)
    pad = blocco((PIEDE.x, p.y, PIEDE.z - 13), (22, 31, 3), 1.5)
    braccio = somma([lama, asta(p - DX * 23.5, p + DX * 23.5, 13, 48, 0.6), asta(GANCIO - DX * 7, GANCIO + DX * 7, 9, 40, 0.6), pad])
    # Sede del capocorda, con la fessura da cui si infila la fune.
    meno(braccio, [asta(p - DX * 50, p + DX * 50, pr + 0.1, 40, 0.1), asta(GANCIO - DX * 20, GANCIO + DX * 20, 4.08, 32, 0.1), blocco(GANCIO + Vector((-6, 0, -9)), (14, 2.1, 9.2), 0)])
    gomma = blocco((PIEDE.x, p.y, PIEDE.z - 19.55), (25, 34, 3.5), 2)
    if variante == "nuovo":
        meno(gomma, [blocco((PIEDE.x + i, p.y, PIEDE.z - 24.4), (2, 27, 2.4), 0.3) for i in (-15, -7.5, 0, 7.5, 15)])
    dorso = blocco((p.x - 5, p.y, PARATIA + 4), (68, 32, 2), 0.5)
    fianchi = [piastra([(-68, PARATIA + 3), (55, PARATIA + 3), (55, PARATIA + 14), (20, p.z + 18), (-20, p.z + 18), (-68, PARATIA + 40)], (p.x, p.y + v, 0), (1, 0, 0), (0, 0, 1), 3, 0.3) for v in (-24, 27)]
    supporto = somma([dorso] + fianchi)
    e = ENTRATA["frizione"]
    meno(supporto, [asta(p - DX * 60, p + DX * 60, pr + 0.1, 40, 0.1), asta(e, e + DIETRO * 40, 9, 40, 0.1)] + [asta((p.x + a, p.y + c, PARATIA - 10), (p.x + a, p.y + c, PARATIA + 25), 4.5, 32, 0.1) for a in (-62, 50) for c in (-14, 14)])
    perno = asta(p - DX * 32, p + DX * 32, pr, 40, 0.6)
    return finito(ID, [(braccio, "braccio", ((0.05, 0.05, 0.055), 0.3, 0.45)), (gomma, "gomma", GOMMA), (supporto, "supporto", ZINCO), (perno, "perno", ACCIAIO)])


if __name__ == "__main__":
    genera(ID, crea)
