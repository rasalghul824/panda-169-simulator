"""Bullone del morsetto tra albero e pignone. z=0 = sotto la testa, gambo verso -Z."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from minuteria import bullone, genera, quote  # noqa: E402

ID = "bullone_snodo_sterzo"


def crea(variante="nuovo"):
    return bullone(ID, quote(ID), 13.0)


if __name__ == "__main__":
    genera(ID, crea)
