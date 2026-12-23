"""Ingranaggio folle della terza, in presa col primario. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import folle, genera  # noqa: E402

ID = "ingranaggio_terza"


def crea(variante="nuovo"):
    return folle(ID, "terza", variante, 15.55, (374.1, 402.9))


if __name__ == "__main__":
    genera(ID, crea)
