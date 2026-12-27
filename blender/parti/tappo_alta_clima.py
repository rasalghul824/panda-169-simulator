"""Tappo della presa di servizio. z=0 = orlo del raccordo."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import ROSSO, tappo  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "tappo_alta_clima"


def crea(variante="nuovo"):
    return tappo(ID, ROSSO)


if __name__ == "__main__":
    genera(ID, crea)
