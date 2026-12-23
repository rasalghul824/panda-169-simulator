"""Paraolio della semiasse, sul collo del giunto."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import genera, paraolio  # noqa: E402

ID = "paraolio_semiasse"


def crea(variante="nuovo"):
    return paraolio(ID, variante)


if __name__ == "__main__":
    genera(ID, crea)
