"""Cappello di un supporto dell'albero a camme. Origine sull'asse, a meta' spessore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import GETTO, P, Point, QC, SU, box, cil, fetta, meno, pezzo, unary_union  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "cappello_camme"


def crea(variante="nuovo"):
    q = quote(ID)
    s, m = q["spessore"] / 2 - 0.2, q["larghezza"] / 2
    sagoma = unary_union([box(0, -m, 12, m), Point(0, 0).buffer(q["altezza"], 48).intersection(box(0, -40, 40, 40))]).difference(Point(0, 0).buffer(QC["diametro_supporti"] / 2 + 0.03, 48))
    o = fetta(sagoma, -s, s, 0.4)
    meno(o, [cil(P(0, 0, z), SU, -5, 30, 3.7, 32, 0.1) for z in (-25.0, 25.0)])
    return pezzo(ID, [(o, "alluminio", GETTO)])


if __name__ == "__main__":
    genera(ID, crea)
