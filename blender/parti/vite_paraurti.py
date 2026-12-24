"""Vite del paraurti con impronta a stella. z=0 = sotto la testa, gambo verso -Z."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, estruso, rifinisci, sottrai  # noqa: E402
from minuteria import bullone, genera, quote  # noqa: E402

ID = "vite_paraurti"


def crea(variante="nuova"):
    q = quote(ID)
    ogg = bullone(ID, q, 1.6)
    # T30: 5,6 mm tra le punte, 4,0 tra le gole.
    stella = [((2.4 + 0.4 * math.cos(6 * a)) * math.cos(a), (2.4 + 0.4 * math.cos(6 * a)) * math.sin(a)) for a in (2 * math.pi * k / 48 for k in range(48))]
    sottrai(ogg, estruso("stella", stella, q["altezza_testa"] - 3.0, q["altezza_testa"] + 3.0))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    genera(ID, crea)
