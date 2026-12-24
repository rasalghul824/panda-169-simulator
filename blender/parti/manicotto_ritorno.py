"""Manicotto di ritorno dal riscaldamento al tubo di ferro della pompa. Percorso trovato attorno agli altri pezzi. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import GOMMA, finito, genera, manicotto_acqua  # noqa: E402

ID = "manicotto_ritorno"


def crea(variante="nuovo"):
    o = manicotto_acqua(ID)
    return finito(ID, [(o, "gomma", GOMMA if variante == "nuovo" else ((0.07, 0.065, 0.055), 0.0, 0.9))])


if __name__ == "__main__":
    genera(ID, crea)
