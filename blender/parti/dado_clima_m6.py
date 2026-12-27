"""Dado dei raccordi. z=0 = faccia d'appoggio, dado verso -Z. Il prigioniero sporge di 9 mm."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from minuteria import dado, genera, quote  # noqa: E402

ID = "dado_clima_m6"


def crea(variante="nuovo"):
    return dado(ID, quote(ID), 0.0, 9.0)


if __name__ == "__main__":
    genera(ID, crea)
