"""Clacson (N30) davanti a sinistra, con la staffa. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import GRIGIO, N30, NERO, ZINCO, finito, fondi, genera, giro, presa, quote, sottrai  # noqa: E402

ID = "clacson"


def crea(variante="nuovo"):
    q, t = quote(ID), N30                 # w = avanti, v = su
    r, s = q["diametro"] / 2, q["spessore"]
    corpo = giro([(0, -s + 14), (r * 0.55, -s + 14), (r * 0.62, -4), (r, -2), (r, 5), (r * 0.8, 9), (0, 14)], t.o, t.w, 64)
    fondi(corpo, giro([(r * 0.2, 11), (r * 0.7, 9), (r * 0.7, 12), (r * 0.2, 14)], t.o, t.w, 64))
    presa_ = presa("N30", 14)
    fondi(presa_, t.box(-8, 8, 16, 26, -20, -8, 1))
    sottrai(presa_, giro([(0, -s + 13.9), (r * 0.55 + 0.1, -s + 13.9), (r * 0.62 + 0.1, -4), (0, -4)], t.o, t.w, 64))
    staffa = t.box(-10, 10, -70, 10, -s + 11, -s + 13.95, 0.4)
    return finito(ID, [(corpo, "tromba", NERO if variante == "nuovo" else ((0.27, 0.13, 0.06), 0.4, 0.85)), (presa_, "presa", GRIGIO), (staffa, "staffa", ZINCO)])


if __name__ == "__main__":
    genera(ID, crea)
