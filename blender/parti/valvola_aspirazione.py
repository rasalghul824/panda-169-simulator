"""Valvola di aspirazione. Origine sulla faccia del fungo, gambo verso l'alto."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import LAVORATO, SU, dipingi, giro, gola_semiconi, pezzo  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "valvola_aspirazione"


def crea(variante="nuova"):
    q = quote(ID)
    r, s, n = q["diametro_testa"] / 2, q["diametro_stelo"] / 2, q["lunghezza"]
    sporca = variante != "nuova"
    x = 2.2 if sporca else 0
    p = [(0, 0), (r - 0.4, 0), (r, 0.4), (r, 1.2), (r - 3, 4.2), (r * 0.52 + x, 8 + x), (r * 0.3 + x, 13), (s + 0.4 + x, 20), (s + x * 0.5, 27), (s, 33)]
    o = giro(p + gola_semiconi(s, n), (0, 0, 0), SU, 64)
    tulipano = lambda c, m: 4.4 < c[0] < 33  # noqa: E731
    dipingi(o, "acciaio", LAVORATO, *([("incrostazione", ((0.045, 0.035, 0.03), 0.1, 0.95), tulipano)] if sporca else []))
    return pezzo(ID, [(o,)])


if __name__ == "__main__":
    genera(ID, crea)
