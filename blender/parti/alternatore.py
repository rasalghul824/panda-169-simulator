"""Alternatore con puleggia a quattro gole. Assi del motore."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, ALTERNATORE, AV, BIANCO, DX, GETTO, MEZZO_SERVIZI, P, PLASTICA, Point, SU, SX, Vector, cil, fetta, fondi, giro, meno, pezzo, scatola, somma, sottrai, unary_union  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "alternatore"


def crea(variante="nuovo"):
    q = quote(ID)
    r, y0, y1 = q["diametro_corpo"] / 2, 216 - q["lunghezza_corpo"], 216.0
    A = Vector((ALTERNATORE.x, 0, ALTERNATORE.z))
    corpo = giro([(0, y0), (r - 12, y0), (r - 2, y0 + 8), (r, y0 + 14), (r, y1 - 14), (r - 2, y1 - 8), (r - 12, y1), (20, y1), (18, y1 + 10), (0, y1 + 10)], A, DX, 96)
    orecchio = unary_union([Point(44, -108).buffer(11, 32), Point(-A.x, A.z).buffer(20)]).convex_hull
    fondi(corpo, fetta(orecchio, 150.05, 162, 0.5))
    vuoti = [cil(P(44, 0, -108), DX, 140, 170, 4.2, 32, 0.1), cil(A, DX, 200, 240, 8.55, 48, 0.1)]
    for k in range(14):
        a = 2 * math.pi * k / 14
        for y in (y0 - 5, y1 - 5):
            vuoti.append(cil(P(-A.x + (r - 25) * math.cos(a), 0, A.z + (r - 25) * math.sin(a)), DX, y, y + 10, 5, 16, 0))
    meno(corpo, vuoti)
    lamierini = giro([(r - 6, y0 + 32), (r + 1.2, y0 + 32), (r + 1.2, y1 - 32), (r - 6, y1 - 32)], A, DX, 96)
    sottrai(corpo, giro([(r - 6.05, y0 + 31.95), (r + 5, y0 + 31.95), (r + 5, y1 - 31.95), (r - 6.05, y1 - 31.95)], A, DX, 96))
    rp, gole = q["diametro_puleggia"] / 2, []
    for k in range(4):
        c = MEZZO_SERVIZI + (k - 1.5) * 3.56
        gole += [(rp, c - 1.45), (rp - 2.9, c - 0.35), (rp - 2.9, c + 0.35), (rp, c + 1.45)]
    puleggia = giro([(0, 201), (8.5, 201), (8.5, 230), (15, 232), (rp + 1.5, 234.5), (rp + 1.5, 236), (rp, 237), *gole, (rp, 253), (rp + 1.5, 254), (rp + 1.5, 255.5), (12, 255.5), (12, 251), (0, 251)], A, DX, 64)
    fondi(puleggia, cil(A, DX, 248, 262, 8, 6, 0.6))
    tacca = cil(A + SU * 20, DX, 255.52, 256, 2, 16, 0)
    morsetto = somma([giro([(0, 0), (9, 0), (9, 6), (3.9, 7), (3.9, 18), (0, 18)], A + DX * (y0 - 0.02) + SU * 8 + AV * 18, SX, 32), scatola(-A.x - 32, -A.x - 12, y0 - 14, y0 - 0.02, A.z - 14, A.z + 14, 2), scatola(-A.x - 20, -A.x + 8, y0 - 5, y0 - 0.02, A.z - 22, A.z + 5, 1)])
    guasto = variante != "nuovo"
    return pezzo(ID, [(corpo, "alluminio", GETTO if not guasto else ((0.30, 0.27, 0.23), 0.6, 0.8)), (lamierini, "lamierini", ACCIAIO_SCURO), (puleggia, "puleggia", ACCIAIO_SCURO), (tacca, "tacca", BIANCO), (morsetto, "morsetti", PLASTICA)])


if __name__ == "__main__":
    genera(ID, crea)
