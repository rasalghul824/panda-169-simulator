"""Interruttore degli stop (I30) dietro il braccio del pedale, sulla sua staffa. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import I30, PLASTICA, ZINCO, finito, fondi, genera, presa, quote, sottrai, tondo  # noqa: E402

ID = "interruttore_stop"


def crea(variante="nuovo"):
    q, t = quote(ID), I30                 # w = indietro, w=0 = braccio del pedale
    a, c = q["larghezza"] / 2, q["corsa"]
    pulsante = t.cil((0, 0, 0.1), (0, 0, c + 2), 4, 24, 0.6)
    corpo = t.lastra(tondo(a, 9, 3), c + 2.05, 38, 0.8)
    fondi(corpo, presa("I30", 8.1))
    # La staffa scende sul supporto della pedaliera, a sinistra del pedale.
    staffa = t.box(-54, a + 5, -11, 11, 18, 20, 0.3)
    sottrai(staffa, t.lastra(tondo(a + 0.1, 9.1, 3), 0, 60, 0))
    fondi(staffa, t.box(-54, -52, -11, 11, -20, 19, 0.3))
    return finito(ID, [(pulsante, "pulsante", ((0.7, 0.7, 0.68), 0, 0.5)), (corpo, "corpo", PLASTICA if variante == "nuovo" else ((0.14, 0.09, 0.05), 0, 0.9)), (staffa, "staffa", ZINCO)])


if __name__ == "__main__":
    genera(ID, crea)
