"""Portellone nudo: senza vetro, serratura e motorino. In sede, chiuso."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import A, Dietro, IND, M, TINTA, contorno_portellone, finito, foro, genera, meno, quote, ritaglio, scatolato, tondo, box, finestra_portellone  # noqa: E402

ID = "portellone"


def crea(variante="buono"):
    s = quote(ID)["spessore"]
    f = finestra_portellone()
    o = scatolato(Dietro, contorno_portellone(), 40.0, s, [(f.buffer(18.0), 7.0)], [f], (contorno_portellone().buffer(-12.0), 12.0))
    meno(o, [ritaglio(Dietro, tondo(box(-430.0, 660.0, 430.0, 815.0), 25.0), 36.0, 52.0)])
    if variante != "buono":                         # ruggine sotto il vetro
        meno(o, [foro(A(842.0 + 6 * (k % 2), M - 160.0 + 13.3 * k, 2790.0), IND, 10.5 - 1.3 * abs(k - 3), 60) for k in range(7)])
    return finito(ID, [(o, "carrozzeria", TINTA)], 40)


if __name__ == "__main__":
    genera(ID, crea)
