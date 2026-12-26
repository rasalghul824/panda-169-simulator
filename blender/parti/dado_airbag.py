"""Dado M6 della centralina airbag. z=0 = faccia d'appoggio, dado verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from minuteria import dado, genera, quote  # noqa: E402

ID = "dado_airbag"


def crea(variante="nuovo"):
    return dado(ID, quote(ID), 2.9, 9.0)


if __name__ == "__main__":
    genera(ID, crea)
