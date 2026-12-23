"""Ingranaggio folle della prima, in presa col primario. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import folle, genera  # noqa: E402

ID = "ingranaggio_prima"


def crea(variante="nuovo"):
    return folle(ID, "prima", variante, 17.05, (295.0, 322.9))


if __name__ == "__main__":
    genera(ID, crea)
