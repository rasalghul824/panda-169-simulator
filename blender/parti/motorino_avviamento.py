"""Motorino di avviamento con elettromagnete e pignone, fuori presa. Assi del motore."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import AVVIAMENTO, DX, IND, LAVORATO, NERO, Point, RAME, SU, affinity, box, cil, fetta, fondi, giro, pezzo, somma, sottrai, unary_union  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "motorino_avviamento"


def crea(variante="nuovo"):
    q = quote(ID)
    r, n, A = q["diametro_corpo"] / 2, int(q["denti"]), AVVIAMENTO
    corpo = giro([(0, -168.5), (r - 2, -168.5), (r, -166), (r, -64), (r - 1, -63)] + [(r - 1, -60), (r, -59), (r, q["lunghezza"] - 176), (r - 3, q["lunghezza"] - 172), (12, q["lunghezza"] - 172), (11, q["lunghezza"] - 168), (0, q["lunghezza"] - 168)], A, DX, 64)
    fondi(corpo, cil(A + SU * 34 + IND * 26, DX, -160, -70, 22, 48, 1.5))
    fondi(corpo, fetta(affinity.translate(unary_union([Point(0, 0).buffer(r + 1, 48), Point(-30, 48).buffer(12), Point(36, -30).buffer(12)]).convex_hull, 25, 132).difference(box(-200, -200, 200, 96)), -168.0, -160, 0.5))
    rc = q["diametro_centraggio"] / 2
    naso = giro([(rc - 7, -176), (rc, -176), (rc, -168.4), (0, -168.4), (0, -173), (rc - 7, -173)], A, DX, 64)
    fondi(corpo, naso)
    contatto_ = somma([giro([(0, -70.5), (17, -70.5), (17, -56), (0, -56)], A + SU * 34 + IND * 26, DX, 32), cil(A + SU * 44 + IND * 26, DX, -58, -42, 4, 24, 0.4), cil(A + SU * 26 + IND * 26, DX, -58, -42, 4, 24, 0.4)])
    sottrai(contatto_, cil(A + SU * 34 + IND * 26, DX, -90, -69.95, 22.5, 48, 0.1))
    modulo = quote("volano")["diametro_corona"] / (quote("volano")["denti"] + 2)
    denti, passo = [], 2 * math.pi / n
    for k in range(n):
        for d, x in ((-0.30, n / 2 - 1.2), (-0.14, n / 2 + 0.8), (0.14, n / 2 + 0.8), (0.30, n / 2 - 1.2)):
            denti.append((25 + x * modulo * math.cos(passo * (k + d)), 132 + x * modulo * math.sin(passo * (k + d))))
    pignone = fetta(denti, -188, -177, 0)
    fondi(pignone, cil(A, DX, -189, -173.05, 6, 32, 0.4))
    return pezzo(ID, [(corpo, "corpo", NERO if variante == "nuovo" else ((0.20, 0.13, 0.08), 0.4, 0.85)), (contatto_, "contatti", RAME), (pignone, "pignone", LAVORATO)])


if __name__ == "__main__":
    genera(ID, crea)
