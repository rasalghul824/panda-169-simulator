"""Elettrovalvola dei vapori benzina (L10) sulla paratia. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import L10, PLASTICA, ZINCO, finito, fondi, genera, presa, quote, sottrai  # noqa: E402

ID = "elettrovalvola_vapori"


def crea(variante="nuovo"):
    q, t = quote(ID), L10                 # w = avanti, v = su
    r, rt = q["diametro"] / 2, q["diametro_tubo"] / 2
    corpo = t.cil((0, -26, 14), (0, 24, 14), r, 48, 1.5)
    fondi(corpo, presa("L10", 9))
    for d in (-1, 1):
        fondi(corpo, t.cil((d * 6, -20, 14), (d * 40, -20, 14), rt, 24, 0.5))
        fondi(corpo, t.cil((d * 34, -20, 14), (d * 37, -20, 14), rt + 0.9, 24, 0.4))
    sottrai(corpo, t.cil((-60, -20, 14), (60, -20, 14), rt - 1.3, 24, 0))
    staffa = t.box(-12, 12, -20, 20, -4, -2.05, 0.3)
    return finito(ID, [(corpo, "corpo", PLASTICA if variante == "nuovo" else ((0.12, 0.10, 0.08), 0, 0.9)), (staffa, "staffa", ZINCO)])


if __name__ == "__main__":
    genera(ID, crea)
