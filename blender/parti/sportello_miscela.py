"""Sportello di miscela: due ali sullo stesso perno, disegnate con la manopola sul freddo. In sede."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import A, CASSA, CORSE, AV, DX, PERNO_M, PLASTICA_SPORTELLO, SOGLIA, SU, VANO, Vector, Y_LEVE, asta, finito, fondi, genera, piastra, quote, scatola  # noqa: E402

ID = "sportello_miscela"


def crea(variante="buono"):
    s = quote(ID)["spessore"] / 2
    su, z = PERNO_M
    y0, y1 = CASSA[2], CASSA[3]
    a, e = math.radians(CORSE["miscela"]), Vector
    corpo = asta(A(su, Y_LEVE[0] + 0.3, z), A(su, y1 - 1.8, z), 3.0, 32, 0.3)
    fondi(corpo, scatola(VANO[0] + 3.0, su, y0 + 3.2, y1 - 3.2, z - s - 3.6, z + s - 3.6, 0.3))       # ala bassa: chiude il radiatore
    # Ala alta: piegata in avanti di tutta la corsa, chiude il passaggio freddo quando quella bassa e' aperta.
    d = SU * math.cos(a) + AV * math.sin(a)
    fondi(corpo, piastra([(y0 + 3.2, 0), (y1 - 3.2, 0), (y1 - 3.2, SOGLIA - su - 2.5), (y0 + 3.2, SOGLIA - su - 2.5)], A(su, 0, z) - DX.cross(d) * s, DX, d, 2 * s, 0.3))
    fondi(corpo, scatola(su - 4, su + 26, *Y_LEVE, z - 4, z + 4, 0.4))
    return finito(ID, [(corpo, "plastica", PLASTICA_SPORTELLO)])


if __name__ == "__main__":
    genera(ID, crea)
