"""Anello di tenuta verde per R134a. Asse Z, centrato."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import anello_or  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "or_clima_piccolo"


def crea(variante="nuovo"):
    return anello_or(ID, variante)


if __name__ == "__main__":
    genera(ID, crea)
