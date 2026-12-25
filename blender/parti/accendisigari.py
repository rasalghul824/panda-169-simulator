"""Accendisigari: pomello e resistenza a spirale che si infila nella presa P50. In sede, a riposo (non premuto)."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import BRUCIATO, P50, PLASTICA, finito, genera, meno, quote  # noqa: E402

ID = "accendisigari"


def crea(variante="buono"):
    q, t = quote(ID), P50
    r, giu = q["diametro_corpo"] / 2, 3.3 - q["lunghezza_corpo"]
    corpo = t.giro([(0, 3.2), (r, 3.2), (r, giu + 0.6), (r - 0.6, giu), (r - 1.2, giu), (r - 1.2, giu + 6.0), (0, giu + 6.0)], lati=64)
    # Spirale: qui anelli uno dentro l'altro, uniti da una barretta.
    anelli = t.giro([(0, giu + 5.9), (0, giu + 3.6), (r - 2.0, giu + 3.6), (r - 2.0, giu + 5.9)], lati=48)
    meno(anelli, [t.giro([(k, giu + 2.0), (k + 0.8, giu + 2.0), (k + 0.8, giu + 5.0), (k, giu + 5.0)], lati=48) for k in (1.6, 3.4, 5.2, 7.0) if k + 0.8 < r - 2.2])
    a = q["diametro_pomello"] / 2
    pomello = t.giro([(0, 3.3), (a - 1.0, 3.3), (a, 4.3), (a, 12.0), (a - 1.5, 14.0), (a - 3.0, 14.4), (a - 4.0, 13.4), (0, 13.0)], lati=64)
    buono = variante == "buono"
    return finito(ID, [(pomello, "pomello", PLASTICA), (corpo, "corpo", ((0.62, 0.62, 0.60), 1.0, 0.35)), (anelli, "spirale", ((0.30, 0.28, 0.27), 0.8, 0.6) if buono else BRUCIATO)])


if __name__ == "__main__":
    genera(ID, crea)
