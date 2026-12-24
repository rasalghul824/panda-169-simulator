"""Sensore ABS posteriore (K72) dietro il piatto del freno. In sede, lato destro."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import K72, PLASTICA, finito, fondi, genera, presa, quote  # noqa: E402

ID = "sensore_abs_post"


def crea(variante="nuovo"):
    q, t = quote(ID), K72                 # w = verso la ruota; u = su
    r, n = q["diametro_sonda"] / 2, q["sporgenza"]
    corpo = t.cil((0, 0, -0.1), (0, 0, -n + 2), r + 2, 40, 1)
    fondi(corpo, t.box(-7, 14 + 8, -7, 7, -14, -4, 1))
    fondi(corpo, presa("K72 dx", 10))
    linguetta = t.box(-17, -r - 1.0, -6, 6, -3, -0.1, 0.3)
    fondi(linguetta, t.cil((-13.5, 0, -7), (-13.5, 0, -2.5), 4.5, 6, 0.4))
    fondi(corpo, linguetta)
    return finito(ID, [(corpo, "plastica", PLASTICA if variante == "nuovo" else ((0.13, 0.10, 0.07), 0, 0.95))])


if __name__ == "__main__":
    genera(ID, crea)
