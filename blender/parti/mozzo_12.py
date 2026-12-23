"""Mozzo del sincronizzatore 1-2. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import genera, mozzo_sincro  # noqa: E402

ID = "mozzo_12"


def crea(variante="nuovo"):
    return mozzo_sincro(ID, "12", 24, 16.9, 15.6)


if __name__ == "__main__":
    genera(ID, crea)
