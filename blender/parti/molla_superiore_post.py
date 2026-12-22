"""Molla superiore, tra le due ganasce sotto il cilindretto.

Origine: asse ruota, faccia del mozzo su cui appoggia il tamburo. +Z = ruota, -X = alto, +Y = avanti.
"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import posa  # noqa: E402
from minuteria import ZINCO, finisci, genera, molla_tirata, quote  # noqa: E402

ID = "molla_superiore_post"
POSTO = (-46.0, 0, -16.6)


def crea(variante="nuova"):
    q = quote(ID)
    return finisci(posa(molla_tirata(ID, q["lunghezza"], q["diametro_esterno"], q["diametro_filo"], q["spire"], 11.5), POSTO), ZINCO)

if __name__ == "__main__":
    genera(ID, crea)
