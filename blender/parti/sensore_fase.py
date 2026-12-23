"""Sensore di fase sul coperchio punterie. z=0 = appoggio, punta verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import PLASTICA, estruso, fondi, pezzo, posa  # noqa: E402
from comune import tornito  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "sensore_fase"


def crea(variante="nuovo"):
    q = quote(ID)
    r, n = q["diametro"] / 2, q["profondita"]
    o = tornito("corpo", [(0, -n), (r - 0.6, -n), (r, -n + 0.6), (r, 0.02), (r + 4, 0.02), (r + 4, 4), (r - 1, 5), (r - 1, 14), (0, 14)], 40)
    fondi(o, posa(estruso("spina", [(-7, -4), (7, -4), (7, 22), (-7, 22)], 0, 11, 1.5), (0, 0, 9)))
    return pezzo(ID, [(o, "plastica", PLASTICA if variante == "nuovo" else ((0.12, 0.08, 0.05), 0.0, 0.95))])


if __name__ == "__main__":
    genera(ID, crea)
