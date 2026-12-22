"""Dado della testina. z=0 = faccia d'appoggio, dado verso -Z. In sede il perno sporge di 12 mm sotto il montante."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from minuteria import dado, genera, quote  # noqa: E402

ID = "dado_testina_ant"


def crea(variante="nuovo"):
    return dado(ID, quote(ID), 0.0, 12.0)


if __name__ == "__main__":
    genera(ID, crea)
