"""Termostato antigelo N86 con la sonda nelle alette. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import termostato_clima  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "termostato_clima"


def crea(variante="nuovo"):
    return termostato_clima(variante)


if __name__ == "__main__":
    genera(ID, crea)
