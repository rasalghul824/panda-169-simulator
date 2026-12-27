"""Sensore lineare di pressione K120. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import sensore_pressione_clima  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "sensore_pressione_clima"


def crea(variante="nuovo"):
    return sensore_pressione_clima(variante)


if __name__ == "__main__":
    genera(ID, crea)
