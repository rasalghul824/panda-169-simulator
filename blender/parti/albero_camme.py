"""Albero a camme: otto eccentrici, tre supporti, bersaglio del sensore di fase, paraolio davanti. Assi del motore, cilindro 1 al PMS di scoppio."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ASSE_CAMME, CAMME, DX, GIU, GOMMA, LAVORATO, P, Point, Polygon, R_CAMME_CAVE, R_FORI_CAMME, SENSORE_FASE_Y, SUPPORTI_CAMME, VALVOLE, affinity, box, centro_alzata, cil, dipingi, fetta, filettato, fondi, giro, pezzo, profilo_camma, sottrai  # noqa: E402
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
    fondi(o, fetta(affinity.translate(Point(0, 0).buffer(22, 48).intersection(box(-30, -30, 30, 0)).union(Point(0, 0).buffer(14, 32)), ASSE_CAMME, 0), SENSORE_FASE_Y - 3, SENSORE_FASE_Y + 3, 0.3))
    sottrai(o, filettato("vite_puleggia_camme", P(ASSE_CAMME, 212, 0), DX, 2, 40, 2))
    # Albero cavo: l'olio entra dalla gola del supporto centrale e arriva agli altri due.
    sottrai(o, giro([(r - 0.8, -2.5), (r + 2, -2.5), (r + 2, 2.5), (r - 0.8, 2.5)], CAMME, DX, 64))
    sottrai(o, cil(CAMME, DX, -160, 163, R_CAMME_CAVE, 32, 0.1))
    for y in SUPPORTI_CAMME:
        sottrai(o, cil(P(ASSE_CAMME, y, 0), GIU, 0, r + 1, R_FORI_CAMME, 20, 0.05))
    labbro = giro([(r + 0.02, 171), (19.95, 168.3), (19.95, 174.8), (17.5, 174.8), (16, 172), (r + 0.02, 172)], CAMME, DX, 64)
    lucido = lambda c, n: abs(n[1]) < 0.2 and math.hypot(c[0] - ASSE_CAMME, c[2]) > r - 0.1 and abs(c[1] - SENSORE_FASE_Y) > 6  # noqa: E731
    dipingi(o, "ghisa", ((0.13, 0.13, 0.135), 0.9, 0.55), ("lucido", LAVORATO, lucido))
    return pezzo(ID, [(o,), (labbro, "paraolio", GOMMA)])


if __name__ == "__main__":
    genera(ID, crea)
