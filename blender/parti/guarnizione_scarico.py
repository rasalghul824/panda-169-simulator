"""Anello di tenuta tra catalizzatore e tubo centrale, stretto dai due labbri. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scarico import FLANGIA, FLANGIA_X, QU, R_LABBRO, VERSO_SCARICO, asta, finito, genera, giro, meno  # noqa: E402

ID = "guarnizione_scarico"


def crea(variante="nuova"):
    r, a, z = QU["diametro_foro"] / 2, R_LABBRO - 0.3, QU["spessore"]
    o = giro([(r, 0.05), (a, 0.05), (a, 0.05 + z), (r, 0.05 + z)], FLANGIA, VERSO_SCARICO, 64)
    if variante == "nuova":
        return finito(ID, [(o, "guarnizione", ((0.30, 0.30, 0.31), 0.6, 0.6))])
    c = FLANGIA + VERSO_SCARICO * 0.8               # il gas si e' scavato una via dal foro al bordo
    meno(o, [asta(c, c - FLANGIA_X * 48, 2.6, 16, 0.1)])
    return finito(ID, [(o, "guarnizione", ((0.05, 0.045, 0.04), 0.0, 0.95))])


if __name__ == "__main__":
    genera(ID, crea)
