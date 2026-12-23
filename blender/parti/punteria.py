"""Bicchierino con pastiglia di registro. Origine sulla faccia alta della pastiglia, asse in verticale."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, CIMA_ASP, LAVORATO, QC, QT, SU, giro, pezzo  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "punteria"


def crea(variante="nuova"):
    q = quote(ID)
    r, h, t, rp = q["diametro"] / 2, q["altezza"], q["spessore_pastiglia"], q["diametro_pastiglia"] / 2
    sotto = QT["altezza_asse_camme"] - QC["diametro_base"] / 2 - q["gioco"] - CIMA_ASP - 0.01  # dove tocca la cima della valvola
    o = giro([(0, -t - 0.02), (rp + 0.03, -t - 0.02), (rp + 0.03, -1.1), (r - 0.5, -1.1), (r, -1.6), (r, -h + 0.5), (r - 0.5, -h), (r - 2.2, -h), (r - 2.2, -sotto - 0.6), (r - 2.8, -sotto), (0, -sotto)], (0, 0, 0), SU, 64)
    if variante == "nuova":
        p = [(0, 0), (rp - 0.3, 0), (rp, -0.3), (rp, -t + 0.3), (rp - 0.3, -t), (0, -t)]
    else:
        p = [(0, -0.5), (6, -0.5), (9, -0.1), (rp - 0.3, 0), (rp, -0.3), (rp, -t + 0.3), (rp - 0.3, -t), (0, -t)]
    return pezzo(ID, [(o, "acciaio", ACCIAIO_SCURO), (giro(p, (0, 0, 0), SU, 64), "pastiglia", LAVORATO if variante == "nuova" else ((0.42, 0.40, 0.38), 1.0, 0.6))])


if __name__ == "__main__":
    genera(ID, crea)
