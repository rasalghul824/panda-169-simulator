"""Bullone del morsetto della testa sferica. z=0 = sotto la testa, gambo verso -Z."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from minuteria import bullone, genera, quote  # noqa: E402

ID = "bullone_sfera_ant"


def crea(variante="nuovo"):
    return bullone(ID, quote(ID), 24.0)


if __name__ == "__main__":
    genera(ID, crea)
