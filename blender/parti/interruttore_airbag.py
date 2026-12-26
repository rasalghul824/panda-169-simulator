"""Interruttore dell'airbag passeggero (H75), nel fianco destro del cassetto: si gira con la chiave dell'auto. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import GRIGIO, H75, NERO, finito, fondi, genera, presa, quote, sottrai  # noqa: E402

ID = "interruttore_airbag"


def crea(variante="buono"):
    q, t = quote(ID), H75                 # w = verso la porta; la faccia per la chiave guarda dentro il cassetto
    r, rf = q["diametro"] / 2, q["diametro_flangia"] / 2
    corpo = t.cil((0, 0, -4.6), (0, 0, -2.7), rf, 48, 0.4)
    fondi(corpo, t.cil((0, 0, -3.0), (0, 0, 14.5), r, 40, 0.6))
    for d in (-1, 1):                     # due denti dietro la parete
        fondi(corpo, t.box(-2.0, 2.0, *sorted((d * (r - 1.0), d * (r + 1.6))), 0.3, 3.0, 0.3))
    fondi(corpo, presa("H75", 8.2))
    sottrai(corpo, t.cil((0, 0, -9.0), (0, 0, -1.4), 7.6, 40, 0))
    rotore = t.cil((0, 0, -4.3), (0, 0, -1.45), 7.4, 40, 0.3)
    sottrai(rotore, t.box(-0.8, 0.8, -4.6, 4.6, -9.0, -2.4, 0))
    return finito(ID, [(corpo, "corpo", NERO if variante == "buono" else ((0.10, 0.12, 0.10), 0.0, 0.9)), (rotore, "rotore", ((0.6, 0.6, 0.58), 1.0, 0.4))])


if __name__ == "__main__":
    genera(ID, crea)
