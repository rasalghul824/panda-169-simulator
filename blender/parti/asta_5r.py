"""Asta di quinta e retro, con la tacca lunga per la leva di retro. In folle. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import ACCIAIO_SCURO, asta, genera, pezzo  # noqa: E402

ID = "asta_5r"


def crea(variante="nuova"):
    return pezzo(ID, [(asta("5r", 508.0), "acciaio", ACCIAIO_SCURO)])


if __name__ == "__main__":
    genera(ID, crea)
