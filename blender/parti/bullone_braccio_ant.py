"""Bullone anteriore del braccio: si avvita nel dado saldato alla culla. z=0 = sotto la testa, gambo verso -Z."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from minuteria import bullone, genera, quote  # noqa: E402

ID = "bullone_braccio_ant"


def crea(variante="nuovo"):
    return bullone(ID, quote(ID), 40.0)


if __name__ == "__main__":
    genera(ID, crea)
