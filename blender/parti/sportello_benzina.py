"""Sportello della bocca del serbatoio, solo a destra. In sede, chiuso."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import Fianco, SPORTELLO, TINTA, finito, fondi, genera, quote, ritaglio, box, tondo  # noqa: E402

ID = "sportello_benzina"


def crea(variante="buono"):
    s = quote(ID)["spessore"]
    o = ritaglio(Fianco, SPORTELLO.buffer(quote(ID)["diametro"] / 2, 48), 0.0, s)
    fondi(o, ritaglio(Fianco, tondo(box(2070.0, 630.0, 2084.0, 664.0), 3.0), s - 0.2, 3.6))
    return finito(ID, [(o, "carrozzeria", TINTA)], 40)


if __name__ == "__main__":
    genera(ID, crea)
