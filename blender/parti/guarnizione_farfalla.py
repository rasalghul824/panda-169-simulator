"""Anello di gomma tra la scatola del filtro e la farfalla. In sede."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import BOCCA, GIOCO, GOMMA, SU, blocco, finito, genera, giro, meno, quote  # noqa: E402

ID = "guarnizione_farfalla"


def crea(variante="nuova"):
    q = quote(ID)
    r, h = q["diametro_interno"] / 2, q["altezza"]
    corpo = giro([(r + 0.3, GIOCO), (27.8, GIOCO), (27.8, h), (24.1, h), (24.1, 8.0), (r + 0.3, 8.0)], BOCCA, SU, 64)
    if variante != "nuova":
        meno(corpo, [blocco((BOCCA.x - h + 2, BOCCA.y + 26 * math.sin(a), BOCCA.z + 26 * math.cos(a)), (5, 0.5, 0.5), 0) for a in (0.3, 1.4, 2.9, 4.4, 5.3)])
    return finito(ID, [(corpo, "gomma", GOMMA if variante == "nuova" else ((0.09, 0.085, 0.08), 0.0, 0.95))])


if __name__ == "__main__":
    genera(ID, crea)
