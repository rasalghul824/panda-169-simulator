"""Dado M6 tra cerniera e portellone. z=0 = faccia d'appoggio, dado verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from portellone_comune import SPORGE_PRIG  # noqa: E402
from minuteria import dado, genera, quote  # noqa: E402

ID = "dado_portellone"


def crea(variante="nuovo"):
    return dado(ID, quote(ID), 0.0, SPORGE_PRIG)

if __name__ == "__main__":
    genera(ID, crea)
