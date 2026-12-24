"""Vetrino fisso dietro la porta posteriore destra, incollato nella fiancata. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import FISSO, Fianco, finito, genera, quote, ritaglio, vetro  # noqa: E402

ID = "vetro_laterale"


def crea(variante="buono"):
    return finito(ID, [(ritaglio(Fianco, FISSO, 4.0, 4.0 + quote(ID)["spessore"]), "vetro", vetro(colore=(0.40, 0.55, 0.56)))])


if __name__ == "__main__":
    genera(ID, crea)
