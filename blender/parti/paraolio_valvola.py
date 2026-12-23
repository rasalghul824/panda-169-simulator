"""Gommino del gambo valvola, con mollina. Origine sulla cima della guida."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import LAVORATO, SU, giro, pezzo  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "paraolio_valvola"


def crea(variante="nuovo"):
    q = quote(ID)
    s, r, h = quote("valvola_aspirazione")["diametro_stelo"] / 2, q["diametro_esterno"] / 2, q["altezza"]
    o = giro([(s + 0.01, h - 2), (s + 0.8, h), (r - 1.4, h), (r - 1.0, h - 1.5), (r - 1.7, h - 2.2), (r - 1.7, h - 3.2), (r - 0.6, h - 4), (r, h - 5), (r, 0.02), (s + 1.4, 0.02), (s + 1.4, h - 4)], (0, 0, 0), SU, 48)
    molla = giro([(r - 1.65, h - 3.15), (r - 0.75, h - 3.15), (r - 0.75, h - 2.25), (r - 1.65, h - 2.25)], (0, 0, 0), SU, 48)
    return pezzo(ID, [(o, "gomma", ((0.06, 0.13, 0.07), 0.0, 0.6) if variante == "nuovo" else ((0.05, 0.035, 0.025), 0.0, 0.9)), (molla, "mollina", LAVORATO)])


if __name__ == "__main__":
    genera(ID, crea)
