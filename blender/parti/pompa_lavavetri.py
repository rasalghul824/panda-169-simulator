"""Pompa lavavetri (N52): due uscite, davanti e dietro. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import GOMMA, N52, PLASTICA, finito, fondi, genera, presa, quote  # noqa: E402

ID = "pompa_lavavetri"


def crea(variante="nuovo"):
    q, t = quote(ID), N52                 # w = giu'
    r, n = q["diametro"] / 2, q["lunghezza"]
    corpo = t.cil((0, 0, -n / 2 + 6), (0, 0, n / 2), r, 40, 1.5)
    fondi(corpo, t.cil((0, 0, -26), (0, 0, -20), r - 3, 32, 0.4))
    fondi(corpo, presa("N52", 8.1))
    for d in (-1, 1):
        fondi(corpo, t.cil((0, d * 5, n / 2 - 9), (28, d * 5, n / 2 - 9), 3, 20, 0.4))
    bocca = t.cil((0, 0, n / 2 + 0.05), (0, 0, n / 2 + 12), 7, 32, 0.8)
    return finito(ID, [(corpo, "corpo", PLASTICA if variante == "nuovo" else ((0.14, 0.09, 0.05), 0, 0.9)), (bocca, "bocca", GOMMA)])


if __name__ == "__main__":
    genera(ID, crea)
