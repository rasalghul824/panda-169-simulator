"""Scatola del riscaldatore, meta' sinistra. In sede. Sagoma ipotizzata: vedi blender/scatola_riscaldatore.py."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import PLASTICA_CHIARA, finito, genera  # noqa: E402
from scatola_riscaldatore import meta  # noqa: E402

ID = "mezza_scatola_sx"


def crea(variante="buona"):
    return finito(ID, [(meta(False), "plastica", PLASTICA_CHIARA)])


if __name__ == "__main__":
    genera(ID, crea)
