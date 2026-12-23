"""Ingranaggio folle della quarta, in presa col primario. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import folle, genera  # noqa: E402

ID = "ingranaggio_quarta"


def crea(variante="nuovo"):
    return folle(ID, "quarta", variante, 14.15, (417.1, 445.9))


if __name__ == "__main__":
    genera(ID, crea)
