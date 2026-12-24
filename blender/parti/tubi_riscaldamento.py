"""I due tubi del radiatore del riscaldamento, uniti da due piastre. In sede."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import A, AV, DAVANTI_SERBATOIO, DX, D_TUBO, FINE_TUBI, IND, Matrix, SPURGO, SU, SU_TUBI, VITE_TUBI, Y_TUBI, Z_PIASTRA, asta, b, blocco, bocchettone, finito, fondi, foro, genera, giro, meno, piastra, quote  # noqa: E402

import motore as MO  # noqa: E402

ID = "tubi_riscaldamento"


def crea(variante="nuovi"):
    q = quote(ID)
    r, s = D_TUBO / 2, q["spessore"]
    m = (SU_TUBI[0] + SU_TUBI[1]) / 2
    ovale = lambda d: _ovale(m, q["interasse"] / 2, d)  # noqa: E731
    corpo = piastra(ovale(r + 5), A(0, Y_TUBI, Z_PIASTRA[0]), DX, SU, Z_PIASTRA[1] - Z_PIASTRA[0], 0.4)
    if DX.cross(SU).dot(IND) < 0:                   # la lastra cresce lungo DX x SU: qui verso avanti
        corpo.data.transform(Matrix.Translation(b(IND * (Z_PIASTRA[1] - Z_PIASTRA[0])) * 0.001))
    seconda = piastra(ovale(r + 4), A(0, Y_TUBI, 338.0), DX, SU, 3.0, 0.3)
    fondi(corpo, seconda)
    for su in SU_TUBI:
        p = A(su, Y_TUBI, Z_PIASTRA[0] + 1)
        fondi(corpo, giro(bocchettone(D_TUBO, p.z - FINE_TUBI), p, AV, 40))
        fondi(corpo, asta(p, A(su, Y_TUBI, DAVANTI_SERBATOIO + 4.0), r, 40, 0.4))
    fondi(corpo, asta(SPURGO, SPURGO - SU * 10.0, 7.5, 32, 0.3))
    q8 = quote("vite_spurgo_riscaldamento")
    vuoti = [asta(A(su, Y_TUBI, FINE_TUBI - 8), A(su, Y_TUBI, DAVANTI_SERBATOIO + 10), r - s, 40, 0.1) for su in SU_TUBI]
    vuoti += [MO.foro(q8, SPURGO, SU, 9.4, 3.0), foro(VITE_TUBI, AV, quote("vite_riscaldatore")["diametro_filetto"] / 2 + 0.4, 9)]
    if variante != "nuovi":
        vuoti += [blocco((-SU_TUBI[0] - 8, Y_TUBI + 2 * (k % 2), FINE_TUBI + 1 + 4 * k), (3, 0.4 + (k % 2), 2.3), 0) for k in range(4)]
    meno(corpo, vuoti)
    return finito(ID, [(corpo, "plastica", ((0.09, 0.09, 0.095), 0.0, 0.5))])


def _ovale(m, h, r):
    """(y, su) attorno ai due tubi."""
    return [(r * math.cos(a), m + h + r * math.sin(a)) for a in (math.pi * k / 16 for k in range(17))] + [(r * math.cos(a), m - h + r * math.sin(a)) for a in (math.pi * k / 16 for k in range(16, 33))]


if __name__ == "__main__":
    genera(ID, crea)
