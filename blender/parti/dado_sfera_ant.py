"""Dado del morsetto della testa sferica. z=0 = faccia d'appoggio, dado verso -Z."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from minuteria import dado, genera, quote  # noqa: E402

ID = "dado_sfera_ant"


def crea(variante="nuovo"):
    return dado(ID, quote(ID), 28.4, quote("bullone_sfera_ant")["lunghezza"])


if __name__ == "__main__":
    genera(ID, crea)
