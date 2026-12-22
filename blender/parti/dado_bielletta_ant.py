"""Dado della bielletta. z=0 = faccia d'appoggio, dado verso -Z. In sede passa 3,5 mm di lamiera o 6 di occhio."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from minuteria import dado, genera, quote  # noqa: E402

ID = "dado_bielletta_ant"


def crea(variante="nuovo"):
    return dado(ID, quote(ID), 0.0, 21.5)


if __name__ == "__main__":
    genera(ID, crea)
