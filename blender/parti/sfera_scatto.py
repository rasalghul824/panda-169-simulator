"""Sfera che cade nelle gole delle aste. Origine al centro."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import DX, LAVORATO, R_SFERA, giro, math, pezzo, scatola, sottrai, quote, genera  # noqa: E402

ID = "sfera_scatto"


def crea(variante="nuova"):
    n = 24
    o = giro([(0, -R_SFERA)] + [(R_SFERA * math.sin(math.pi * k / n), -R_SFERA * math.cos(math.pi * k / n)) for k in range(1, n)] + [(0, R_SFERA)], (0, 0, 0), DX, 48)
    if variante != "nuova":     # schiacciata dalla parte dell'asta, che qui guarda -Y
        sottrai(o, scatola(-9, 9, -9, -R_SFERA + 0.5, -9, 9, 0))
    return pezzo(ID, [(o, "acciaio", LAVORATO if variante == "nuova" else ((0.40, 0.33, 0.26), 1.0, 0.5))])


if __name__ == "__main__":
    genera(ID, crea)
