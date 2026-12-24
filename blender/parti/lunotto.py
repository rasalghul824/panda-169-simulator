"""Lunotto termico incollato nel portellone, con le resistenze. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import Dietro, box, finestra_portellone, finito, fondi, genera, quote, ritaglio, vetro  # noqa: E402

ID = "lunotto"


def crea(variante="buono"):
    s = quote(ID)["spessore"]
    f = finestra_portellone()
    v = ritaglio(Dietro, f.buffer(16.0), 2.0, 2.0 + s)
    # Piste stampate dentro, unite ai lati da due collettori; quando una e' interrotta li' il vetro resta appannato.
    k = 340.0
    p = ritaglio(Dietro, box(-k - 6, 925.0, -k, 1165.0), 2.5 + s, 2.8 + s)
    fondi(p, ritaglio(Dietro, box(k, 925.0, k + 6, 1165.0), 2.5 + s, 2.8 + s))
    for i in range(8):
        su = 935.0 + 31.0 * i
        fondi(p, ritaglio(Dietro, box(-k - 1, su, k + 1, su + 1.6), 2.5 + s, 2.8 + s))
    if variante != "buono":
        from porte import meno
        meno(p, [ritaglio(Dietro, box(120.0, 1050.0, 124.0, 1068.0), 0.0, 20.0)])
    return finito(ID, [(v, "vetro", vetro()), (p, "resistenza", ((0.35, 0.16, 0.05), 0.4, 0.6))])


if __name__ == "__main__":
    genera(ID, crea)
