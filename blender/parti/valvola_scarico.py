"""Valvola di scarico. Origine sulla faccia del fungo, gambo verso l'alto."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import LAVORATO, SU, dipingi, giro, gola_semiconi, pezzo, piano, sottrai  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "valvola_scarico"


def crea(variante="nuova"):
    q = quote(ID)
    r, s, n = q["diametro_testa"] / 2, q["diametro_stelo"] / 2, q["lunghezza"]
    p = [(0, 0), (r - 0.4, 0), (r, 0.4), (r, 1.2), (r - 3, 4.2), (r * 0.52, 8), (r * 0.3, 13), (s + 0.4, 20), (s, 27)]
    o = giro(p + gola_semiconi(s, n), (0, 0, 0), SU, 64)
    if variante != "nuova":
        sottrai(o, piano([(-2.6, r + 3), (-1.4, r - 3.4), (0.6, r - 4.6), (2.0, r - 2.8), (3.6, r + 3)], -2, 9, 0))
    fungo = lambda c, m: c[0] < 20  # noqa: E731
    return pezzo(ID, [(dipingi(o, "acciaio", LAVORATO, ("fungo", ((0.40, 0.33, 0.27), 0.8, 0.55) if variante == "nuova" else ((0.62, 0.58, 0.52), 0.4, 0.85), fungo)),)])


if __name__ == "__main__":
    genera(ID, crea)
