"""Forcella della quinta, spinata sull'asta fuori dalla scatola. In folle. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import forcella, genera  # noqa: E402

ID = "forcella_5"


def crea(variante="nuova"):
    return forcella(ID, "5r", variante, 37.0, 32.5, 0)


if __name__ == "__main__":
    genera(ID, crea)
