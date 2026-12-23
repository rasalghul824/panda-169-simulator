"""Mozzo del sincronizzatore della quinta. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import genera, mozzo_sincro  # noqa: E402

ID = "mozzo_5"


def crea(variante="nuovo"):
    return mozzo_sincro(ID, "5", 24, 13.8, 12.6)


if __name__ == "__main__":
    genera(ID, crea)
