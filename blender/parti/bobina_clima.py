"""Bobina della frizione elettromagnetica, con la spina L20. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import bobina_clima  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "bobina_clima"


def crea(variante="nuova"):
    return bobina_clima(variante)


if __name__ == "__main__":
    genera(ID, crea)
