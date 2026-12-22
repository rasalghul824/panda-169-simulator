"""Coperchietto a pressione che chiude il mozzo.

Origine: asse ruota, faccia del mozzo su cui appoggia il tamburo. +Z = ruota, -X = alto, +Y = avanti.
"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import tornito  # noqa: E402
from minuteria import genera, finisci, quote  # noqa: E402

ID = "coperchietto_post"
SEDE = 4.0


def crea(variante="nuovo"):
    q = quote(ID)
    r, h, s = q["diametro"] / 2 - 0.02, q["altezza"], q["spessore"]
    cima = SEDE + h
    fuori = [(r, SEDE), (r, 13.05), (r + 1.8, 13.05), (r + 1.8, 15), (r, 15.6), (r - 0.5, cima - 6), (r - 4, cima - 1.6), (r - 9, cima), (0, cima)]
    dentro = [(0, cima - s), (r - 9.2, cima - s), (r - 4.7, cima - s - 1.4), (r - s - 0.5, cima - 6.4), (r - s, 14), (r - s, SEDE)]
    return finisci(tornito(ID, fuori + dentro, 96), ((0.72, 0.71, 0.68), 1.0, 0.25))

if __name__ == "__main__":
    genera(ID, crea)
