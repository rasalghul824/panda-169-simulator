"""Bottone a pressione del pannello. z=0 = sotto la testa, gambo verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import tornito  # noqa: E402
from minuteria import finisci, genera, quote  # noqa: E402

ID = "bottone_portellone"


def crea(variante="nuovo"):
    q = quote(ID)
    r, g, n = q["diametro_testa"] / 2, q["diametro_gambo"] / 2, q["lunghezza"]
    o = tornito(ID, [(0, -n), (1.4, -n), (g, -n + 4.0), (g, -n + 5.5), (g - 0.8, -n + 6.5), (g - 0.8, 0), (r - 0.4, 0), (r, 0.5), (r, 1.4), (r - 1.2, 2.4), (0, 2.8)], 40)
    return finisci(o, ((0.09, 0.09, 0.10), 0.0, 0.7), "plastica")

if __name__ == "__main__":
    genera(ID, crea)
