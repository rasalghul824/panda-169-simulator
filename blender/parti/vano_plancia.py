"""Vano portaoggetti centrale, in cima alla plancia: copre due viti. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from plancia import GRIGIO_PLANCIA, SU, VANO, VITI_CIELO, asta, finito, genera, meno, scatola  # noqa: E402

ID = "vano_plancia"


def crea(variante="buono"):
    su0, su1, y0, y1, z0, z1 = VANO
    o = scatola(*VANO, 3.0)
    meno(o, [scatola(su0 + 9.0, su1 + 10, y0 + 4, y1 - 4, z0 + 4, z1 - 4, 1.0)] + [asta(p - SU * 10, p + SU * 6.6, 8.5, 32, 0.1) for p in VITI_CIELO])
    return finito(ID, [(o, "plastica", GRIGIO_PLANCIA)])


if __name__ == "__main__":
    genera(ID, crea)
