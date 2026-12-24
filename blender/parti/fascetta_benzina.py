"""Fascetta a vite del manicotto della benzina. Asse del foro lungo Z, centrata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from alimentazione import finito, genera  # noqa: E402

ID = "fascetta_benzina"


def crea(variante="nuova"):
    from raffreddamento import fascetta
    return finito(ID, [(fascetta(ID), "acciaio", ((0.62, 0.62, 0.63), 1.0, 0.3))])


if __name__ == "__main__":
    genera(ID, crea)
