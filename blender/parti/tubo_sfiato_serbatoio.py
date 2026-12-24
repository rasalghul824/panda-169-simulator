"""Tubo di sfiato: l'aria del serbatoio torna alla bocca durante il pieno. In sede, coi due raccordi rapidi."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from alimentazione import genera, tubo_rapido  # noqa: E402

ID = "tubo_sfiato_serbatoio"


def crea(variante="nuovo"):
    if variante == "nuovo":
        return tubo_rapido(ID, ((0.06, 0.06, 0.065), 0.0, 0.5))
    return tubo_rapido(ID, ((0.22, 0.20, 0.17), 0.0, 0.85), ((0.30, 0.19, 0.06), 0.0, 0.8))


if __name__ == "__main__":
    genera(ID, crea)
