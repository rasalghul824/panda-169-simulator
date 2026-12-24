"""Gancio saldato sotto la scocca. Origine al centro del foro alto del gommino, piastra verso +y."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scarico import DX, MEZZO_GOMMINO, QN, SCOCCA, Vector, blocco, finito, fondi, genera, giro, tubo  # noqa: E402

ID = "gancio_scarico"


def crea(variante="nuovo"):
    r, h, s = QN["diametro_perno"] / 2, QN["altezza_gancio"], MEZZO_GOMMINO + 0.1
    o = tubo([Vector((0, -s - 0.5, 0)), Vector((0, s + 9, 0)), Vector((-3, s + 12, 0)), Vector((-h + 1.5, s + 12, 0))], r, 24)
    fondi(o, giro([(0, s), (r + 3, s), (r + 3, s + 3), (0, s + 3)], (0, 0, 0), DX, 24))
    fondi(o, giro([(0, s), (r + 2.5, s), (r + 2.5, s + 1.5), (r - 1.5, s + 6), (0, s + 6)], (0, 0, 0), -DX, 24))
    fondi(o, blocco((-h - 0.5, s + 8, 0), (2, 22, 20), 0.5))
    return finito(ID, [(o, "scocca", SCOCCA)])


if __name__ == "__main__":
    genera(ID, crea)
