"""Sensore posizione farfalla (K56) in cima all'alberino. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import K56, PLASTICA, ZINCO, finito, fondi, genera, presa, quote, tondo, unisci  # noqa: E402

ID = "sensore_farfalla"


def crea(variante="nuovo"):
    q, t = quote(ID), K56
    a, h = q["larghezza"] / 2, q["altezza"]
    corpo = t.lastra(tondo(a - 6, 13, 6), 0.1, h, 1.0)
    fondi(corpo, t.lastra(tondo(a, 7, 5), 0.1, 5, 0.5))
    fondi(corpo, presa("K56", 18))
    viti = [t.cil((d * (a - 2.9), 0, 5.05), (d * (a - 2.9), 0, 8), 2.7, 24, 0.4) for d in (1,)]
    return finito(ID, [(corpo, "plastica", PLASTICA if variante == "nuovo" else ((0.13, 0.12, 0.10), 0, 0.9)), (unisci(viti, "viti"), "viti", ZINCO)])


if __name__ == "__main__":
    genera(ID, crea)
