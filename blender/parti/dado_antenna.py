"""Dado M10 basso della base dell'antenna. z=0 = faccia d'appoggio, dado verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import SOTTO_ANTENNA  # noqa: E402
from minuteria import dado, genera, quote  # noqa: E402

ID = "dado_antenna"


def crea(variante="nuovo"):
    return dado(ID, quote(ID), SOTTO_ANTENNA, 12.0)


if __name__ == "__main__":
    genera(ID, crea)
