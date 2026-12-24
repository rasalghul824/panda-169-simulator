"""Interruttore della retromarcia (I20) avvitato sul cambio. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import I20, OTTONE, PLASTICA, finito, fondi, genera, giro, presa, quote  # noqa: E402

ID = "interruttore_retromarcia"


def crea(variante="nuovo"):
    q, t = quote(ID), I20
    r, c = q["diametro_filetto"] / 2, q["chiave"] / 1.7321
    ottone = t.cil((0, 0, -5), (0, 0, 5), r - 0.1, 32, 0.8)
    fondi(ottone, giro([(0, 0.1), (c, 0.1), (c, 10), (0, 10)], t.o, t.w, 6))
    plastica = t.cil((0, 0, 10.05), (0, 0, 29), 9, 32, 1)
    fondi(plastica, presa("I20", 8.1))
    return finito(ID, [(ottone, "ottone", OTTONE), (plastica, "plastica", PLASTICA if variante == "nuovo" else ((0.12, 0.10, 0.08), 0, 0.9))])


if __name__ == "__main__":
    genera(ID, crea)
