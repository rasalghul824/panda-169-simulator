"""Tenditore automatico della cinghia. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import tenditore_clima  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "tenditore_clima"


def crea(variante="nuovo"):
    return tenditore_clima(variante)


if __name__ == "__main__":
    genera(ID, crea)
