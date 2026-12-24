"""Interruttore del freno a mano (I40) sotto la leva. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import ACCIAIO, I40, OSSIDO, PLASTICA, PORTE, V, asta, finito, fondi, genera, quote, tondo  # noqa: E402

ID = "interruttore_freno_mano"


def crea(variante="nuovo"):
    q, t = quote(ID), I40                 # w = giu'
    r, c = q["diametro"] / 2, q["corsa"]
    pulsante = t.cil((0, 0, 0.0), (0, 0, c + 6), 2.2, 20, 0.5)
    corpo = t.cil((0, 0, c + 6.05), (0, 0, 36), r, 32, 0.8)
    fondi(corpo, t.lastra(tondo(8, 7, 2), 26, 34, 0.5))
    fondi(corpo, asta(V(PORTE["I40"][0]) + V((0, 0, 0.1)), V(PORTE["I40"][0]) + V((0, 0, 16)), 3.0, 16, 0.2))
    return finito(ID, [(pulsante, "pulsante", ACCIAIO), (corpo, "corpo", PLASTICA if variante == "nuovo" else OSSIDO)])


if __name__ == "__main__":
    genera(ID, crea)
