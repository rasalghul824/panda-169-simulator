"""Piattello della frizione: la bobina lo attira contro la puleggia. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import piattello_clima  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "piattello_clima"


def crea(variante="nuovo"):
    return piattello_clima(variante)


if __name__ == "__main__":
    genera(ID, crea)
