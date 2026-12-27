"""Stazione di ricarica, attaccata alle due prese. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import stazione_clima  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "stazione_clima"


def crea(variante="pronta"):
    return stazione_clima(variante)


if __name__ == "__main__":
    genera(ID, crea)
