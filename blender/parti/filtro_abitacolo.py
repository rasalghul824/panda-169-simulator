"""Filtro abitacolo a pieghe. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import filtro_abitacolo  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "filtro_abitacolo"


def crea(variante="nuovo"):
    return filtro_abitacolo(variante)


if __name__ == "__main__":
    genera(ID, crea)
