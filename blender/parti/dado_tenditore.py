"""Dado del tenditore. z=0 = faccia d'appoggio, dado verso -Z. Il prigioniero sporge di 11.0 mm."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from minuteria import dado, genera, quote  # noqa: E402

ID = "dado_tenditore"


def crea(variante="nuovo"):
    return dado(ID, quote(ID), 0.0, 11.0)


if __name__ == "__main__":
    genera(ID, crea)
