"""Condensatore a flusso parallelo coi due blocchetti e il porta filtro. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import condensatore_clima  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "condensatore_clima"


def crea(variante="nuovo"):
    return condensatore_clima(variante)


if __name__ == "__main__":
    genera(ID, crea)
