"""Rinvio della selezione: il cavo tira la sfera in alto, la forca alza e abbassa l'albero di comando. In folle. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import ACCIAIO_SCURO, COMANDO, DX, LAVORATO, P, PERNO_RINVIO, Point, SFERA_SELEZIONE, SU, box, cil, fetta, fondi, genera, pezzo, quote, sottrai  # noqa: E402
from comandi_sfere import sfera_con_gambo  # noqa: E402

ID = "rinvio_selezione"


def crea(variante="buono"):
    q = quote(ID)
    (u, z), (za, s) = PERNO_RINVIO, COMANDO
    c, rp = P(u, -s, z), q["diametro_perno"] / 2
    o = cil(c, DX, -19, 19, 7.5, 40, 0.5)
    for v in (-1, 1):
        a, b_ = sorted((v * 14.8, v * 18.8))
        fondi(o, fetta(Point(u, z).buffer(8.1, 24).union(Point(u, za).buffer(5, 24)).convex_hull, -s + a, -s + b_, 0.4))
        fondi(o, cil(P(u, -s, za), DX * v, 9.0, 16, 2.85, 24, 0.3))
    us = SFERA_SELEZIONE[0]
    fondi(o, fetta(Point(u, z).buffer(8.6, 24).union(box(us - 12, z - 5, us - 9, z + 5)).convex_hull, -s - 3, -s + 3, 0.4))
    fondi(o, sfera_con_gambo(P(us, -s, z), SU, q["diametro_sfera"] / 2, 11))
    sottrai(o, cil(c, DX, -40, 40, rp + 0.08, 32, 0.1))
    perno = cil(c, DX, -29, 30, rp, 32, 0.5)
    return pezzo(ID, [(o, "leva", ACCIAIO_SCURO if variante == "buono" else ((0.30, 0.15, 0.08), 0.4, 0.85)), (perno, "perno", LAVORATO)])


if __name__ == "__main__":
    genera(ID, crea)
