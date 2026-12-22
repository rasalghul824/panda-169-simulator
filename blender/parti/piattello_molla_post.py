"""Anello di gomma tra molla e scocca. z=0 = faccia contro la scocca, il resto verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import tornito  # noqa: E402
from minuteria import finisci, genera, quote  # noqa: E402

ID = "piattello_molla_post"


def crea(variante="nuovo"):
    q = quote(ID)
    ri, re, s = q["diametro_interno"] / 2, q["diametro_esterno"] / 2, q["spessore"]
    ogg = tornito(ID, [(ri, 0), (re - 0.6, 0), (re, -0.6), (re, -s + 0.6), (re - 0.6, -s), (ri, -s)], 96)
    return finisci(ogg, ((0.03, 0.03, 0.032), 0.0, 0.8), "gomma")


if __name__ == "__main__":
    genera(ID, crea)
