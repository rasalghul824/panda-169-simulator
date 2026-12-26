"""Dado M8 basso del braccio. z=0 = faccia d'appoggio, dado verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from minuteria import dado, genera, quote  # noqa: E402

ID = "dado_tergicristallo"


def crea(variante="nuovo"):
    q = quote(ID)
    return dado(ID, q, 0.05, q["altezza"] + 1.4)


if __name__ == "__main__":
    genera(ID, crea)
