"""Fascetta a vite. Asse del foro lungo Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from raffreddamento import fascetta, finito, genera  # noqa: E402

ID = "fascetta_piccola"


def crea(variante="nuova"):
    return finito(ID, [(fascetta(ID), "acciaio", ((0.62, 0.62, 0.63), 1.0, 0.3))])


if __name__ == "__main__":
    genera(ID, crea)
