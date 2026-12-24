"""Interruttore inerziale (I50) col pulsante di riarmo. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import I50, PLASTICA, ZINCO, finito, fondi, genera, presa, quote, tondo  # noqa: E402

ID = "interruttore_inerziale"


def crea(variante="nuovo"):
    q, t = quote(ID), I50                 # w = su
    a, h = q["larghezza"] / 2, q["altezza"]
    corpo = t.lastra(tondo(a, a, 6), 0, h - 14, 1.2)
    fondi(corpo, t.cil((0, 0, h - 15), (0, 0, h - 6), 13, 40, 1))
    fondi(corpo, presa("I50", 8))
    scattato = variante != "nuovo"
    pulsante = t.cil((0, 0, h - 5.95), (0, 0, h + (6 if scattato else 0)), 9, 32, 1.2)
    staffa = t.box(-a - 12, a + 12, a + 0.05, a + 2, 4, 26, 0.4)
    return finito(ID, [(corpo, "corpo", PLASTICA), (pulsante, "pulsante", ((0.65, 0.06, 0.04), 0, 0.4)), (staffa, "staffa", ZINCO)])


if __name__ == "__main__":
    genera(ID, crea)
