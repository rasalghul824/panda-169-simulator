"""Vite di spurgo del radiatore, di plastica. z=0 = sotto la testa, gambo verso -Z."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from minuteria import bullone, genera, quote  # noqa: E402

ID = "vite_spurgo_radiatore"


def crea(variante="nuova"):
    return bullone(ID, quote(ID), 1.5, ((0.04, 0.04, 0.045), 0.0, 0.5))


if __name__ == "__main__":
    genera(ID, crea)
