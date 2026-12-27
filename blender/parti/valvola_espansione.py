"""Valvola di espansione a blocchetto. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import valvola_espansione  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "valvola_espansione"


def crea(variante="nuova"):
    return valvola_espansione(variante)


if __name__ == "__main__":
    genera(ID, crea)
