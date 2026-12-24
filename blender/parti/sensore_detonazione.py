"""Sensore di detonazione (K50) sul basamento, con la sua vite. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import K50, OTTONE, PLASTICA, ZINCO, finito, fondi, genera, giro, presa, quote  # noqa: E402

from minuteria import gambo  # noqa: E402

ID = "sensore_detonazione"


def crea(variante="nuovo"):
    q, t = quote(ID), K50
    r, h, rv = q["diametro"] / 2, q["altezza"], q["diametro_filetto"] / 2
    corpo = giro([(rv + 0.4, 0.6), (r, 0.6), (r, h - 0.6), (rv + 0.4, h - 0.6)], t.o, t.w, 48)
    fondi(corpo, presa("K50", 16))
    boccola = giro([(rv + 0.15, 0.05), (rv + 3, 0.05), (rv + 3, 0.55), (rv + 0.15, 0.55)], t.o, t.w, 32)
    vite = giro([(0, -q["lunghezza_filetto"]), *gambo(rv, q["passo_filetto"], q["lunghezza_filetto"]), (rv, 0.6), (rv, h + 1), (0, h + 1)], t.o, t.w, 48)
    fondi(vite, giro([(0, h - 0.5), (7.5, h - 0.5), (7.5, h + 7), (0, h + 7)], t.o, t.w, 6))
    return finito(ID, [(corpo, "plastica", PLASTICA), (boccola, "boccola", OTTONE), (vite, "vite", ZINCO if variante == "nuovo" else ((0.27, 0.13, 0.06), 0.4, 0.85))])


if __name__ == "__main__":
    genera(ID, crea)
