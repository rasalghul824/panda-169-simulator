"""Coperchio con lo scarico della condensa. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import vaschetta_condensa  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "vaschetta_condensa"


def crea(variante="buona"):
    return vaschetta_condensa(variante)


if __name__ == "__main__":
    genera(ID, crea)
