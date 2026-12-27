"""Evaporatore a piastre coi due tubi verso la valvola. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import evaporatore_clima  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "evaporatore_clima"


def crea(variante="nuovo"):
    return evaporatore_clima(variante)


if __name__ == "__main__":
    genera(ID, crea)
