"""Sensore di pressione e temperatura aria (K43) sul collettore di aspirazione. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import BRUCIATO, GRIGIO, K43, PLASTICA, ZINCO, finito, fondi, genera, presa, quote, tondo  # noqa: E402

ID = "sensore_pressione"


def crea(variante="nuovo"):
    q, t = quote(ID), K43
    a, r = q["larghezza"] / 2, q["diametro_becco"] / 2
    corpo = t.lastra(tondo(14, 12, 4), 0.1, 20, 0.8)
    fondi(corpo, t.lastra(tondo(a, 9, 5), 0.1, 4, 0.5))
    fondi(corpo, presa("K43", 9))
    becco = t.cil((0, 0, -12), (0, 0, 0.05), r, 32, 0.6)
    vite = t.cil((-a + 4, 0, 4.05), (-a + 4, 0, 8), 3.4, 6, 0.4)
    return finito(ID, [(corpo, "plastica", PLASTICA), (becco, "becco", GRIGIO if variante == "nuovo" else BRUCIATO), (vite, "vite", ZINCO)])


if __name__ == "__main__":
    genera(ID, crea)
