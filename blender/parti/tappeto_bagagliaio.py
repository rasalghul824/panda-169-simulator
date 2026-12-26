"""Coperchio rigido del bagagliaio col suo tappeto, appoggiato sul ruotino di scorta. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scorta import SU_COPERCHIO  # noqa: E402
from interni import FELTRO, M, finito, genera, meno, quote, scatola  # noqa: E402

ID = "tappeto_bagagliaio"


def crea(variante="asciutto"):
    s = quote(ID)["spessore"]
    o = scatola(SU_COPERCHIO, SU_COPERCHIO + s, M - 368.0, M + 368.0, 2076.0, 2738.0, 1.2)
    return finito(ID, [(o, "feltro", FELTRO if variante == "asciutto" else ((0.03, 0.03, 0.035), 0.0, 0.35))])


if __name__ == "__main__":
    genera(ID, crea)
