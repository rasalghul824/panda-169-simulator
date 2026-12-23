"""Perno della retro, piantato nella campana. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import C, RINVIO, LAVORATO, genera, pezzo, quote  # noqa: E402

ID = "perno_retro"


def crea(variante="nuovo"):
    q = quote(ID)
    return pezzo(ID, [(C(RINVIO, 256, 256 + q["lunghezza"], q["diametro"] / 2, 64, 1.0), "acciaio", LAVORATO)])


if __name__ == "__main__":
    genera(ID, crea)
