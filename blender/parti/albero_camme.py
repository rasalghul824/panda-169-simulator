"""Albero a camme: otto eccentrici, tre supporti, bersaglio del sensore di fase, paraolio davanti. Assi del motore, cilindro 1 al PMS di scoppio."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ASSE_CAMME, CAMME, DX, GOMMA, LAVORATO, P, Point, Polygon, SENSORE_FASE_Y, VALVOLE, affinity, box, centro_alzata, dipingi, fetta, filettato, fondi, giro, pezzo, profilo_camma, sottrai  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "albero_camme"


def crea(variante="nuovo"):
    q = quote(ID)
    r, l = q["diametro_supporti"] / 2, q["larghezza_camma"] / 2
    asse = [(0, -167.4), (r - 0.6, -167.4), (r, -166.8), (r, -144.2), (12, -143), (12, -13), (r, -11.8), (r, 11.8), (12, 13), (12, 143), (r, 144.2), (r, 192.6), (r - 0.4, 193), (10.5, 193), (10.5, 208.5), (10, 209), (0, 209)]
    o = giro(asse, CAMME, DX, 64)
    for i, t, y in VALVOLE:
        profilo = profilo_camma(180 - centro_alzata(i, t) / 2)
        if variante != "nuovo" and (i, t) == (1, "s"):
            profilo = list(Polygon(profilo).intersection(Point(0, 0).buffer(q["diametro_base"] / 2 + 3.4, 64)).exterior.coords)[:-1]
        fondi(o, fetta(affinity.translate(Polygon(profilo), ASSE_CAMME, 0), y - l, y + l, 0.3))
    # Mezzo disco: il sensore lo vede una volta ogni due giri di manovella.
    fondi(o, fetta(affinity.translate(Point(0, 0).buffer(22, 48).intersection(box(-30, -30, 30, 0)).union(Point(0, 0).buffer(14, 32)), ASSE_CAMME, 0), SENSORE_FASE_Y - 5, SENSORE_FASE_Y + 5, 0.3))
    sottrai(o, filettato("vite_puleggia_camme", P(ASSE_CAMME, 212, 0), DX, 2, 40, 2))
    labbro = giro([(r + 0.02, 171), (19.95, 168.3), (19.95, 174.8), (17.5, 174.8), (16, 172), (r + 0.02, 172)], CAMME, DX, 64)
    lucido = lambda c, n: abs(n[1]) < 0.2 and math.hypot(c[0] - ASSE_CAMME, c[2]) > r - 0.1 and abs(c[1] - SENSORE_FASE_Y) > 6  # noqa: E731
    dipingi(o, "ghisa", ((0.13, 0.13, 0.135), 0.9, 0.55), ("lucido", LAVORATO, lucido))
    return pezzo(ID, [(o,), (labbro, "paraolio", GOMMA)])


if __name__ == "__main__":
    genera(ID, crea)
