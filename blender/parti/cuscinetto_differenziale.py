"""Cuscinetto del differenziale: anelli e rulli."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import cuscinetto, genera  # noqa: E402

ID = "cuscinetto_differenziale"


def crea(variante="nuovo"):
    return cuscinetto(ID, variante)


if __name__ == "__main__":
    genera(ID, crea)
