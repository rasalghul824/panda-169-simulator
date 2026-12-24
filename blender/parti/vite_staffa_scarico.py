"""Vite della staffa del catalizzatore. z=0 = sotto la testa, gambo verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from minuteria import bullone, genera, quote  # noqa: E402

ID = "vite_staffa_scarico"


def crea(variante="nuova"):
    return bullone(ID, quote(ID), 1.0)


if __name__ == "__main__":
    genera(ID, crea)
