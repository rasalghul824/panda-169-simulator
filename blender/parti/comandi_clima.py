"""Pannello dei comandi della versione col clima: quello del riscaldamento, piu' il pulsante col fiocco e la sua spia. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_fili import PRESA_H80, PULSANTE  # noqa: E402
from comandi_riscaldatore import crea as pannello  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "comandi_clima"


def crea(variante="buoni"):
    return pannello(variante, ID, (*PULSANTE, PRESA_H80))


if __name__ == "__main__":
    genera(ID, crea)
