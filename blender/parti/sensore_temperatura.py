"""Sensore di temperatura (K36) avvitato sul corpo del termostato. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import K36, K36_VERSO, OTTONE, finito, fondi, genera, giro, presa, quote  # noqa: E402

from minuteria import gambo  # noqa: E402

ID = "sensore_temperatura"


def crea(variante="nuovo"):
    q = quote(ID)
    p, v = K36.o, K36_VERSO
    ottone = giro([(0, -18), (3.2, -18), (4, -16.8), (4, -q["lunghezza_filetto"]), *gambo(q["diametro_filetto"] / 2, q["passo_filetto"], q["lunghezza_filetto"]), (q["chiave"] / 2 + 1, 0.05), (q["chiave"] / 2 + 1, 1.6), (0, 1.6)], p, v, 40)
    fondi(ottone, giro([(0, 1), (q["chiave"] / 1.7321, 1), (q["chiave"] / 1.7321, 9), (0, 9)], p, v, 6))
    collo = giro([(0, 9.05), (8.5, 9.05), (8.5, 14), (7, 16), (7, 33), (0, 33)], p, v, 32)
    fondi(collo, presa("K36", 8.1))
    return finito(ID, [(ottone, "ottone", OTTONE), (collo, "plastica", ((0.05, 0.22, 0.08), 0, 0.5) if variante == "nuovo" else ((0.10, 0.08, 0.05), 0, 0.9))])


if __name__ == "__main__":
    genera(ID, crea)
