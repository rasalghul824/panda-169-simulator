"""Guarnizione della testata, multistrato. Assi del motore."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import CILINDRI, PIANO, Point, Polygon, R_VITE_OLIO, SOTTO_TESTA, VITE_OLIO, VITI_TESTA, box, dipingi, pezzo, piano, unary_union  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "guarnizione_testata"


def crea(variante="nuova"):
    q = quote(ID)
    fori = [Point(0, y).buffer(q["diametro_foro"] / 2, 48) for y in CILINDRI] + [Point(z, y).buffer(R_VITE_OLIO if (y, z) == VITE_OLIO else 5.2, 16) for y, z in VITI_TESTA] + [Point(z, y).buffer(3.6, 12) for y in CILINDRI for z in (-46.0, 46.0)]
    foglio = box(-q["larghezza"] / 2, -q["lunghezza"] / 2, q["larghezza"] / 2, q["lunghezza"] / 2).buffer(-6).buffer(6)
    if variante != "nuova":
        fori.append(Polygon([(-5, 74), (3, 73), (6, 84), (-3, 83)]))
    o = piano(foglio.difference(unary_union(fori)), PIANO, SOTTO_TESTA, 0)
    bruciato = lambda c, n: math.hypot(c[1] - 78, c[2]) < 24  # noqa: E731
    dipingi(o, "acciaio", ((0.42, 0.44, 0.47), 1.0, 0.4), *([("bruciatura", ((0.03, 0.025, 0.02), 0.2, 0.9), bruciato)] if variante != "nuova" else []))
    return pezzo(ID, [(o,)])


if __name__ == "__main__":
    genera(ID, crea)
