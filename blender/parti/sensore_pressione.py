"""Sensore di pressione e temperatura aria (K43) sul collettore di aspirazione. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import BRUCIATO, GRIGIO, K43, PLASTICA, ZINCO, finito, fondi, genera, giro, presa, quote, sottrai, tondo  # noqa: E402

from minuteria import gambo  # noqa: E402
from motore import VITE_K43  # noqa: E402

ID = "sensore_pressione"


def crea(variante="nuovo"):
    q, t = quote(ID), K43
    a, r = q["larghezza"] / 2, q["diametro_becco"] / 2
    corpo = t.lastra(tondo(14, 12, 4), 0.1, 20, 0.8)
    fondi(corpo, t.lastra(tondo(a, 9, 5), 0.1, 4, 0.5))
    fondi(corpo, presa("K43", 9))
    sottrai(corpo, t.cil((-VITE_K43, 0, -3), (-VITE_K43, 0, 6), 2.65, 32, 0))
    becco = t.cil((0, 0, -12), (0, 0, 0.05), r, 32, 0.6)
    n, p = q["lunghezza_filetto"], t.p(-VITE_K43, 0, 0)
    vite = giro([(0, -n), *gambo(q["diametro_filetto"] / 2, q["passo_filetto"], n), (2.45, 0.6), (2.45, 5), (0, 5)], p, t.w, 40)
    fondi(vite, giro([(0, 4.05), (4.6, 4.05), (4.6, 8), (0, 8)], p, t.w, 6))
    return finito(ID, [(corpo, "plastica", PLASTICA), (becco, "becco", GRIGIO if variante == "nuovo" else BRUCIATO), (vite, "vite", ZINCO)])


if __name__ == "__main__":
    genera(ID, crea)
