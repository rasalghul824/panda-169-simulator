"""Supporto motore della versione col clima: la cinghia passa sotto. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import supporto_motore_clima  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "supporto_motore_clima"


def crea(variante="nuovo"):
    return supporto_motore_clima(variante)


if __name__ == "__main__":
    genera(ID, crea)
