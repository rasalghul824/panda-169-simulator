"""Vite del telaio delle forcelle. z=0 = sotto la testa, gambo verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import bullone, genera, quote  # noqa: E402

ID = "vite_telaio_forcelle"


def crea(variante="nuova"):
    return bullone(ID, quote(ID), 5.5)


if __name__ == "__main__":
    genera(ID, crea)
