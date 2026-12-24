"""Condotto a ventaglio dalla scatola del riscaldatore alla fessura sotto il parabrezza. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from plancia import CONDOTTO, T, canale, finito, genera, parabrezza  # noqa: E402

ID = "condotto_parabrezza"


def crea(variante="buono"):
    return finito(ID, [(canale(parabrezza(), T), "plastica", CONDOTTO)])


if __name__ == "__main__":
    genera(ID, crea)
