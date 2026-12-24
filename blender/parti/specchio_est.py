"""Specchio esterno destro sul triangolo davanti al vetro. In sede; il sinistro lo specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import A, Fianco, PLASTICA_NERA, PORTE, SU, blocco, box, finito, fondi, genera, meno, pelle, quote, ritaglio, scatola, tondo  # noqa: E402

ID = "specchio_est"


def crea(variante="buono"):
    q = quote(ID)
    base = ritaglio(Fianco, tondo(PORTE["ant"].buffer(-9.0).intersection(box(480.0, 846.0, 541.0, 1000.0)), 8.0), -5.0, -0.2)
    y0 = pelle(520.0, 852.0) + 0.3
    fondi(base, scatola(852.0, 876.0, y0, y0 + 46.0, 508.0, 538.0, 4))
    k, h, p = q["larghezza"], q["altezza"], q["profondita"]
    guscio_ = scatola(856.0, 856.0 + h, y0 + 34.0, y0 + 34.0 + k, 522.0 - p / 2, 522.0 + p / 2, 13)
    meno(guscio_, [scatola(863.0, 849.0 + h, y0 + 41.0, y0 + 27.0 + k, 522.0 + p / 2 - 14.0, 620.0, 2)])
    fondi(base, guscio_)
    pezzi = [(base, "plastica", PLASTICA_NERA)]
    if variante == "buono":
        pezzi.append((scatola(865.0, 847.0 + h, y0 + 43.0, y0 + 25.0 + k, 522.0 + p / 2 - 13.9, 522.0 + p / 2 - 10.5, 0.5), "specchio", ((0.75, 0.78, 0.80), 1.0, 0.03)))
    return finito(ID, pezzi, 40)


if __name__ == "__main__":
    genera(ID, crea)
