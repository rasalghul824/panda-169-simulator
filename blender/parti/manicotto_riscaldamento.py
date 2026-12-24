"""Manicotto dal termostato al radiatore del riscaldamento. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import GOMMA, finito, genera, manicotto_acqua  # noqa: E402

ID = "manicotto_riscaldamento"


def crea(variante="nuovo"):
    o = manicotto_acqua(ID, 0.0 if variante == "nuovo" else 6.0)
    return finito(ID, [(o, "gomma", GOMMA if variante == "nuovo" else ((0.07, 0.065, 0.055), 0.0, 0.9))])


if __name__ == "__main__":
    genera(ID, crea)
