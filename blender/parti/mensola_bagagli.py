"""Mensola sopra il bagagliaio, sfilabile. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import CHIARO, FELTRO, M, finito, genera, quote, scatola  # noqa: E402

ID = "mensola_bagagli"


def crea(variante="buona"):
    q = quote(ID)
    k = q["larghezza"] / 2
    o = scatola(866.0, 866.0 + q["spessore"], M - k, M + k, 2690.0 - q["profondita"], 2690.0, 4)
    return finito(ID, [(o, "feltro", FELTRO)])


if __name__ == "__main__":
    genera(ID, crea)
