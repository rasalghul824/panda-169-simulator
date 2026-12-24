"""Motorino passo passo del minimo (N74) dietro il corpo farfallato. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import ACCIAIO, BRUCIATO, GRIGIO, N74, PLASTICA, finito, fondi, genera, giro, presa, quote, tondo  # noqa: E402

ID = "attuatore_minimo"


def crea(variante="nuovo"):
    q, t = quote(ID), N74
    r = q["diametro"] / 2
    flangia = t.lastra(tondo(r + 3, 12, 5), 0.1, 4, 0.4)
    corpo = t.cil((0, 0, 4.05), (0, 0, 33), r - 2, 40, 1.2)
    fondi(corpo, presa("N74", q["lunghezza"] - 32))
    punta = giro([(0, -14), (3, -14), (6, -6), (6, 0.05), (0, 0.05)], t.o, t.w, 32)
    return finito(ID, [(flangia, "flangia", ACCIAIO), (corpo, "corpo", PLASTICA), (punta, "punta", GRIGIO if variante == "nuovo" else BRUCIATO)])


if __name__ == "__main__":
    genera(ID, crea)
