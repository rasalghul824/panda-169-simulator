"""Cinghia 5PK1145. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import cinghia_clima  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "cinghia_clima"


def crea(variante="nuova"):
    return cinghia_clima(variante)


if __name__ == "__main__":
    genera(ID, crea)
