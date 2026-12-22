"""Vite superiore dell'ammortizzatore. z=0 = sotto la testa, gambo verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from minuteria import bullone, genera, quote  # noqa: E402

ID = "vite_ammortizzatore_post"
LISCIO = 22.0


def crea(variante="nuova"):
    return bullone(ID, quote(ID), LISCIO)


if __name__ == "__main__":
    genera(ID, crea)
