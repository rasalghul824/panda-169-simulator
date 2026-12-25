"""Lampada W5W trasparente, tutta vetro. z=0 = fondo dello zoccolo, bulbo verso +Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import estruso, fondi, tornito  # noqa: E402
from elettrico import finito, trasparente  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "lampada_w5w"


def crea(variante="nuova"):
    q = quote(ID)
    r, n = q["diametro"] / 2, q["altezza"]
    o = tornito("bulbo", [(0, 8), (3.6, 8), (r, 11), (r, n - 4.5), (r * 0.82, n - 1.8), (r * 0.45, n - 0.4), (0, n)], 32)
    fondi(o, estruso("zoccolo", [(-4.75, -1.2), (4.75, -1.2), (4.75, 1.2), (-4.75, 1.2)], 0, 9.5, 0.3))
    buona = variante == "nuova"
    return finito(ID, [(o, "vetro", trasparente("vetro", (0.9, 0.92, 0.95) if buona else (0.05, 0.04, 0.04), 0.35 if buona else 0.95))])

if __name__ == "__main__":
    genera(ID, crea)
