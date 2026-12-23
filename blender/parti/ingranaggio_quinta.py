"""Ingranaggio folle della quinta, in presa col primario. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import folle, genera  # noqa: E402

ID = "ingranaggio_quinta"


def crea(variante="nuovo"):
    return folle(ID, "quinta", variante, 13.95, (463.1, 493.9))


if __name__ == "__main__":
    genera(ID, crea)
