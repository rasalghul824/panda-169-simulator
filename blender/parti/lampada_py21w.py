"""Lampada PY21W a baionetta. z=0 = fondo dello zoccolo, bulbo verso +Z."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import cilindro, fondi, tornito  # noqa: E402
from elettrico import OTTONE, finito, trasparente  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "lampada_py21w"


def crea(variante="nuova"):
    q = quote(ID)
    r, n = q["diametro"] / 2, q["altezza"]
    base = tornito("base", [(0, 0), (2.4, 0), (2.8, 0.8), (6.6, 1.2), (7.5, 2.2), (7.5, 18), (0, 18)], 40)
    fondi(base, cilindro((0, 0, 7), (8.8, 0, 7), 1.0, 16, 0.2))
    fondi(base, cilindro((0, 0, 7), (-7.6, 4.4, 7), 1.0, 16, 0.2))        # sfalsati: 150 gradi
    vetro = tornito("vetro", [(0, 18.05), (6.6, 18.05), (6.8, 21), *[(r * math.sin(a), n - r - r * math.cos(a)) for a in (math.radians(g) for g in range(36, 180, 8))], (0, n)], 48)
    buona = variante == "nuova"
    return finito(ID, [(base, "base", OTTONE if buona else ((0.30, 0.2, 0.1), 0.8, 0.7)), (vetro, "vetro", trasparente("vetro", (0.98, 0.55, 0.10) if buona else (0.05, 0.04, 0.04), 0.5 if buona else 0.95))])

if __name__ == "__main__":
    genera(ID, crea)
