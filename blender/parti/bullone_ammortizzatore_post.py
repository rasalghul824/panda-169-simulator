"""Bullone inferiore dell'ammortizzatore. z=0 = sotto la testa, gambo verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from minuteria import bullone, genera, quote  # noqa: E402

ID = "bullone_ammortizzatore_post"
LISCIO = 95.0


def crea(variante="nuova"):
    return bullone(ID, quote(ID), LISCIO)


if __name__ == "__main__":
    genera(ID, crea)
