"""Cornice attorno al quadro strumenti, a scatto nella plancia. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from plancia import FINESTRA_QUADRO, GIOCO, GRIGIO_PLANCIA, Z_FACCIA, finito, fondi, genera, meno, quote, scatola  # noqa: E402

ID = "cornice_quadro"


def crea(variante="buona"):
    q = quote(ID)
    su0, su1, y0, y1 = FINESTRA_QUADRO
    f, s = Z_FACCIA + GIOCO, q["spessore"]
    o = scatola(su0 + 0.6, su1 - 0.6, y0 + 0.6, y1 - 0.6, f + 3 - q["profondita"], f + 2.5, 1.0)
    fondi(o, scatola(su0 - 2, su1 + 5, y0 - 5, y1 + 5, f, f + 3, 0.8))
    meno(o, [scatola(su0 + 0.6 + s, su1 - 0.6 - s, y0 + 0.6 + s, y1 - 0.6 - s, 500, 760, 0)])
    return finito(ID, [(o, "plastica", GRIGIO_PLANCIA)])


if __name__ == "__main__":
    genera(ID, crea)
