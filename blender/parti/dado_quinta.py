"""Dado in cima a primario e secondario. z=0 = faccia d'appoggio, dado verso -Z. Il filetto sporge di 13 mm."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import genera, quote  # noqa: E402

ID = "dado_quinta"


from minuteria import dado  # noqa: E402

ACCIAIO = ((0.45, 0.45, 0.46), 1.0, 0.35)


def crea(variante="nuovo"):
    return dado(ID, quote(ID), 0.0, 13.0, ACCIAIO)


if __name__ == "__main__":
    genera(ID, crea)
