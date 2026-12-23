"""Molletta a U che ferma il capo della guaina nella staffa. Asse Z = cavo; si infila lungo -Y, cioe' dall'alto."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from minuteria import finisci, genera, quote  # noqa: E402
from comune import estruso  # noqa: E402
from shapely.geometry import Point, box  # noqa: E402

ID = "molletta_cavo"


def crea(variante="nuova"):
    q = quote(ID)
    r, l, t = q["apertura"] / 2, q["larghezza"] / 2, q["spessore"] / 2
    # Nel gioco -Y del disegno e' l'alto: la bocca della U guarda in basso (+Y).
    s = box(-l, -9.5, l, 9).buffer(-2).buffer(2)
    s = s.difference(Point(0, 0).buffer(r, 32)).difference(box(-r + 0.35, 0, r - 0.35, 20)).buffer(-0.2).buffer(0.2)
    return finisci(estruso(ID, list(s.simplify(0.02).exterior.coords)[:-1], -t, t, 0.2), ((0.45, 0.45, 0.46), 1.0, 0.3), "acciaio")


if __name__ == "__main__":
    genera(ID, crea)
