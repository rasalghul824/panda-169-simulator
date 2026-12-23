"""Piattello della molla e due semiconi. Origine sul bordo alto dei semiconi."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, LAVORATO, SU, giro, pezzo, scatola, sottrai, unisci  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "piattello_valvola"


def crea(variante="nuovo"):
    q = quote(ID)
    r, h = q["diametro"] / 2, q["altezza"]
    o = giro([(5.4, 0), (r - 0.4, -0.2), (r, -0.6), (r, -2.58), (8.8, -2.58), (8.4, -h), (4.4, -h)], (0, 0, 0), SU, 64)
    s = quote("valvola_aspirazione")["diametro_stelo"] / 2
    semi = []
    for v in (-1, 1):
        c = giro([(s + 0.01, 0), (5.36, 0), (4.37, -h), (s + 0.01, -h), (s + 0.01, -5.05), (s - 0.55, -4.95), (s - 0.55, -3.05), (s + 0.01, -2.95)], (0, 0, 0), SU, 48)
        sottrai(c, scatola(-20, 20, -20, 20, *sorted((v * 0.25, -v * 20)), 0))
        semi.append(c)
    return pezzo(ID, [(o, "acciaio", ACCIAIO_SCURO), (unisci(semi, "s"), "semiconi", LAVORATO)])


if __name__ == "__main__":
    genera(ID, crea)
