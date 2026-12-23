"""Collettore di scarico in tubo con catalizzatore attaccato. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import CATALIZZATORE, DADI_COLLETTORE, IND, P, PORTO, Point, SCARICHI, SONDA, SONDA_VERSO, SU, cil, dipingi, filettato, fondi, giro, meno, parete, passante, pezzo, scatola, sottrai, tubo_cavo, unary_union  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "collettore_scarico"


def crea(variante="nuovo"):
    q = quote(ID)
    r, s, rc, C = q["diametro_tubi"] / 2, q["spessore"], q["diametro_catalizzatore"] / 2, CATALIZZATORE
    centro = lambda k: P(200, C.y + (14, 13, -13, -14)[k], C.z + (12, -12, -12, 12)[k])  # noqa: E731
    linea = lambda k, z0: [P(PORTO, SCARICHI[k], z0), P(PORTO, SCARICHI[k], -100), P(PORTO + 4, SCARICHI[k] * 0.55 + C.y * 0.45, -132 - (14 if k in (1, 2) else 0)), P(218, centro(k).y, centro(k).z), centro(k)]  # noqa: E731
    pancia = lambda d: giro([(0, 40 + d), (24 - d, 40 + d), (24 - d, 46), (rc - d, 66 + d), (rc - d, 168 - d), (30 - d, 206 - d), (0, 206 - d)], C, SU, 64)  # noqa: E731
    uscita = [P(48, C.y, C.z), P(15, C.y, C.z), P(-40, -42, -132), P(-86, -45, -124)]
    o = pancia(0)
    fondi(o, tubo_cavo(uscita, 22))
    fondi(o, giro([(0, 0), (34, 0), (34, 8), (0, 8)], uscita[-1], uscita[-2] - uscita[-1], 48))
    for k in range(4):
        su, giu = [(u, y) for u, y in DADI_COLLETTORE if abs(y - SCARICHI[k]) < 22 and u > PORTO], [(u, y) for u, y in DADI_COLLETTORE if abs(y - SCARICHI[k]) < 22 and u < PORTO]
        sagoma = unary_union([Point(SCARICHI[k], PORTO).buffer(16, 32)] + [Point(y, u).buffer(9, 24) for u, y in su + giu]).convex_hull
        fondi(o, tubo_cavo(linea(k, -67), r))
        fondi(o, parete(sagoma, -73, -63.05, 0.4))
    sensore = SONDA - SONDA_VERSO * 14
    fondi(o, cil(sensore, SONDA_VERSO, -14, 13.95, 13, 32, 0.5))
    vuoti = [pancia(s), tubo_cavo(uscita, 22 - s), giro([(0, -10), (22.6 - s, -10), (22.6 - s, 6), (0, 6)], uscita[-1], uscita[-2] - uscita[-1], 48)]
    vuoti += [tubo_cavo(linea(k, -50), r - s) for k in range(4)] + [passante(P(u, y, -73), IND, 4.4, -30, 20) for u, y in DADI_COLLETTORE]
    vuoti.append(filettato("sonda_lambda", SONDA, SONDA_VERSO, -1, 30, 1))
    meno(o, vuoti)
    if variante != "nuovo":
        sottrai(o, scatola(PORTO - 8, PORTO + 16, SCARICHI[2] - 9, SCARICHI[2] + 9, -91, -89.8, 0))
    ceramica = giro([(0, 76), (rc - s - 0.2, 76), (rc - s - 0.2, 156), (0, 156)], C, SU, 64)
    caldo = lambda c, n: c[0] > 160  # noqa: E731
    dipingi(o, "acciaio", ((0.40, 0.36, 0.31), 1.0, 0.45), ("bruno", ((0.33, 0.24, 0.17), 0.9, 0.5) if variante == "nuovo" else ((0.23, 0.13, 0.08), 0.6, 0.85), caldo))
    return pezzo(ID, [(o,), (ceramica, "ceramica", ((0.60, 0.55, 0.45), 0.0, 0.9))])


if __name__ == "__main__":
    genera(ID, crea)
