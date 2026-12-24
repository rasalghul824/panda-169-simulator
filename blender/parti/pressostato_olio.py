"""Interruttore di pressione olio (K30) sul basamento. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import K30, PLASTICA, ZINCO, finito, fondi, genera, giro, presa, quote  # noqa: E402

ID = "pressostato_olio"


def crea(variante="nuovo"):
    q, t = quote(ID), K30
    r, c = q["diametro_filetto"] / 2, q["chiave"] / 1.7321
    acciaio = t.cil((0, 0, -11), (0, 0, 5), r - 0.1, 32, 0.8)
    fondi(acciaio, giro([(0, 0.1), (c, 0.1), (c, 11), (0, 11)], t.o, t.w, 6))
    plastica = giro([(0, 11.05), (10, 11.05), (10, 20), (6, 24), (6, 33), (0, 33)], t.o, t.w, 32)
    fondi(plastica, presa("K30", 8.1, 0.6))
    voci = [(acciaio, "acciaio", ZINCO), (plastica, "plastica", PLASTICA)]
    if variante != "nuovo":
        voci[1] = (plastica, "plastica", ((0.10, 0.06, 0.02), 0.2, 0.12))
    return finito(ID, voci)


if __name__ == "__main__":
    genera(ID, crea)
