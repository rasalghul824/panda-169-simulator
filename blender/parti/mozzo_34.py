"""Mozzo del sincronizzatore 3-4. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import genera, mozzo_sincro  # noqa: E402

ID = "mozzo_34"


def crea(variante="nuovo"):
    return mozzo_sincro(ID, "34", 24, 15.4, 14.2)


if __name__ == "__main__":
    genera(ID, crea)
