"""Batteria nella vaschetta: poli DIN conici, spia ottica, maniglia. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import BATTERIA, GIU, PIOMBO, POLO_N, POLO_P, SU, finito, fondi, genera, giro, quote, sottrai, tondo  # noqa: E402

ID = "batteria"


def crea(variante="carica"):
    q, t = quote(ID), BATTERIA
    a, k, h = q["lunghezza"] / 2, q["larghezza"] / 2, q["altezza"]
    alto = -(h - 18.0)                    # w = giu': il coperchio sta a -172
    corpo = t.lastra(tondo(a - 1.5, k - 1.5, 5), alto + 24.05, 0, 1.0)
    coperchio = t.lastra(tondo(a, k, 6), alto, alto + 24, 1.0)
    for i in range(6):
        sottrai(coperchio, t.cil((-75 + 30 * i, -36, alto - 5), (-75 + 30 * i, -36, alto + 2), 10.5, 32, 0.1))
        fondi(coperchio, t.cil((-75 + 30 * i, -36, alto + 0.4), (-75 + 30 * i, -36, alto + 3), 9.6, 24, 0.3))
    sottrai(coperchio, t.cil((0, 14, alto - 5), (0, 14, alto + 1.5), 7.02, 32, 0.05))
    spia = t.cil((0, 14, alto + 0.3), (0, 14, alto + 1.45), 6.9, 32, 0.1)
    poli = []
    for p, nome in ((POLO_P, "polo_positivo"), (POLO_N, "polo_negativo")):
        r = q[nome] / 2
        o = giro([(0, 0.05), (r + 5, 0.05), (r + 5, 1.5), (r, 1.5), (r - 0.95, 17.4), (r - 1.6, 18), (0, 18)], p + GIU * 0, SU, 48)
        poli.append(o)
    carica = variante == "carica"
    voci = [(corpo, "cassa", ((0.05, 0.05, 0.055), 0, 0.5)), (coperchio, "coperchio", ((0.11, 0.11, 0.12), 0, 0.55)),
            (spia, "spia", ((0.05, 0.6, 0.12), 0, 0.2) if carica else ((0.01, 0.01, 0.01), 0, 0.2)), (poli[0], "polo_positivo", PIOMBO), (poli[1], "polo_negativo", PIOMBO)]
    return finito(ID, voci)


if __name__ == "__main__":
    genera(ID, crea)
