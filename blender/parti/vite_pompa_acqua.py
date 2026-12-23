"""Vite della pompa acqua. z=0 = sotto la testa, gambo verso -Z."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from minuteria import bullone, genera, quote  # noqa: E402

ID = "vite_pompa_acqua"


def crea(variante="nuova"):
    return bullone(ID, quote(ID), 10.0)


if __name__ == "__main__":
    genera(ID, crea)
