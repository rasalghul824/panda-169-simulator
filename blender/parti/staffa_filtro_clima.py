"""Fascetta del filtro disidratatore. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import staffa_filtro_clima  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "staffa_filtro_clima"


def crea(variante="nuova"):
    return staffa_filtro_clima(variante)


if __name__ == "__main__":
    genera(ID, crea)
