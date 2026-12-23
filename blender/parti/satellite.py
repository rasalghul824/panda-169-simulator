"""Satellite: ingranaggio conico folle sul perno. Origine nel centro del differenziale, asse verso +Y."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import TEMPRATO, conico, genera, pezzo, quote  # noqa: E402

ID = "satellite"


def crea(variante="nuovo"):
    return pezzo(ID, [(conico(quote(ID), quote("planetario")["denti"], False), "acciaio", TEMPRATO)])


if __name__ == "__main__":
    genera(ID, crea)
