"""Dado M12 del bullone basso dell'ammortizzatore e di quello della boccola. z=0 = faccia d'appoggio, dado verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from minuteria import dado, genera, quote  # noqa: E402

ID = "dado_assale_post"
PRESA, BULLONE = 60.16, 75.0  # boccola; per l'ammortizzatore 110,16 e 125: stessa differenza, filetti in fase


def crea(variante="nuovo"):
    return dado(ID, quote(ID), PRESA, BULLONE)


if __name__ == "__main__":
    genera(ID, crea)
