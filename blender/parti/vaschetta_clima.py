"""Vaschetta dell'acqua separata dal radiatore. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import vaschetta_clima  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "vaschetta_clima"


def crea(variante="nuova"):
    return vaschetta_clima(variante)


if __name__ == "__main__":
    genera(ID, crea)
