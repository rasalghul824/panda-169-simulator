"""Compressore a spirali, con le due spirali e l'albero dentro. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import compressore_clima  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "compressore_clima"


def crea(variante="nuovo"):
    return compressore_clima(variante)


if __name__ == "__main__":
    genera(ID, crea)
