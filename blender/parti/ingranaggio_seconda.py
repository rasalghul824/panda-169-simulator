"""Ingranaggio folle della seconda, in presa col primario. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import folle, genera  # noqa: E402

ID = "ingranaggio_seconda"


def crea(variante="nuovo"):
    return folle(ID, "seconda", variante, 15.55, (345.1, 373.9))


if __name__ == "__main__":
    genera(ID, crea)
