"""Guarnizione tra catalizzatore e tubo centrale. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scarico import FLANGIA, FLANGIA_X, MOTORE, QU, VERSO_SCARICO, asta, b, finito, flangia, genera, meno, posa, sagoma_flangia  # noqa: E402

ID = "guarnizione_scarico"


def crea(variante="nuova"):
    o = posa(flangia(sagoma_flangia(QU["diametro_foro"] / 2), 0.05, 0.05 + QU["spessore"], 0.2), b(MOTORE))
    if variante == "nuova":
        return finito(ID, [(o, "guarnizione", ((0.30, 0.30, 0.31), 0.6, 0.6))])
    c = FLANGIA + VERSO_SCARICO * 0.8      # il gas si e' scavato una via dal foro al bordo, tra due prigionieri
    meno(o, [asta(c, c - FLANGIA_X * 48, 2.6, 16, 0.1)])
    return finito(ID, [(o, "guarnizione", ((0.05, 0.045, 0.04), 0.0, 0.95))])


if __name__ == "__main__":
    genera(ID, crea)
