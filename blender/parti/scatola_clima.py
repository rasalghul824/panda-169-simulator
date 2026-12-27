"""Scatola del climatizzatore, due gusci. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import scatola_clima  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "scatola_clima"


def crea(variante="buona"):
    return scatola_clima(variante)


if __name__ == "__main__":
    genera(ID, crea)
