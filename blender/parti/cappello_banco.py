"""Cappello di un supporto di banco. Origine sull'asse dell'albero, a meta' spessore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import GHISA, P, Point, Polygon, SU, cil, fetta, fondi, meno, pezzo, scatola  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "cappello_banco"


def crea(variante="nuovo"):
    q = quote(ID)
    r, m, h, s = quote("blocco_motore")["diametro_sede_banco"] / 2, q["larghezza"] / 2, q["altezza"], q["spessore"] / 2
    sagoma = Polygon([(0, -m), (-h + 6, -m), (-h, -m + 6), (-h, m - 6), (-h + 6, m), (0, m)]).difference(Point(0, 0).buffer(r, 48))
    sagoma = sagoma if sagoma.geom_type == "Polygon" else max(sagoma.geoms, key=lambda g: g.area)
    o = fetta(sagoma, -s, s, 0.3)
    fondi(o, scatola(-h - 3, -h + 2, -s + 3, s - 3, -14, 14, 1.0))
    meno(o, [cil(P(0, 0, z), SU, -80, 20, 5.2, 32, 0.1) for z in (-34.0, 34.0)])
    return pezzo(ID, [(o, "ghisa", GHISA)])


if __name__ == "__main__":
    genera(ID, crea)
