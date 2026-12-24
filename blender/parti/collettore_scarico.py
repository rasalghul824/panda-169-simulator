"""Collettore di scarico in tubo con catalizzatore attaccato. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import BORCHIE, CATALIZZATORE, DADI_COLLETTORE, DADO_FLANGIA, DX, FACCIA_BORCHIE, FIANCO_STAFFA, IND, P, PORTO, PRIGIONIERI, Point, SCARICHI, SONDA, SONDA_VALLE, SONDA_VALLE_VERSO, SONDA_VERSO, SU, USCITA_SCARICO, U_BORCHIE, VERSO_SCARICO, VITE_STAFFA_TUBO, cil, dipingi, filettato, flangia, fondi, giro, meno, parete, passante, pezzo, prigioniero, sagoma_flangia, scatola, sottrai, tubo_cavo, unary_union  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "collettore_scarico"


def crea(variante="nuovo"):
    q = quote(ID)
    r, s, rc, C = q["diametro_tubi"] / 2, q["spessore"], q["diametro_catalizzatore"] / 2, CATALIZZATORE
    centro = lambda k: P(200, C.y + (14, 13, -13, -14)[k], C.z + (12, -12, -12, 12)[k])  # noqa: E731
    linea = lambda k, z0: [P(PORTO, SCARICHI[k], z0), P(PORTO, SCARICHI[k], -100), P(PORTO + 4, SCARICHI[k] * 0.55 + C.y * 0.45, -132 - (14 if k in (1, 2) else 0)), P(218, centro(k).y, centro(k).z), centro(k)]  # noqa: E731
    pancia = lambda d: giro([(0, 40 + d), (24 - d, 40 + d), (24 - d, 46), (rc - d, 66 + d), (rc - d, 168 - d), (30 - d, 206 - d), (0, 206 - d)], C, SU, 64)  # noqa: E731
    uscita = USCITA_SCARICO
    borchie = [P(U_BORCHIE, C.y, C.z) + v * FACCIA_BORCHIE for v in BORCHIE]
    o = pancia(0)
    fondi(o, tubo_cavo(uscita, 22))
    fondi(o, flangia(sagoma_flangia(0, False), -8, 0))
    for v in PRIGIONIERI:
        fondi(o, prigioniero(uscita[-1] + v + VERSO_SCARICO * DADO_FLANGIA, VERSO_SCARICO, 4.0, 1.25, 11.0, DADO_FLANGIA + 6))
    for c, v in zip(borchie, BORCHIE):
        fondi(o, cil(c, v, -11, 0, 7, 32, 0.4))
    for k in range(4):
        su, giu = [(u, y) for u, y in DADI_COLLETTORE if abs(y - SCARICHI[k]) < 22 and u > PORTO], [(u, y) for u, y in DADI_COLLETTORE if abs(y - SCARICHI[k]) < 22 and u < PORTO]
        sagoma = unary_union([Point(SCARICHI[k], PORTO).buffer(16, 32)] + [Point(y, u).buffer(9, 24) for u, y in su + giu]).convex_hull
        fondi(o, tubo_cavo(linea(k, -67), r))
        fondi(o, parete(sagoma, -73, -63.05, 0.4))
    sensore = SONDA - SONDA_VERSO * 14
    fondi(o, cil(sensore, SONDA_VERSO, -14, 13.95, 13, 32, 0.5))
    fondi(o, cil(SONDA_VALLE, SONDA_VALLE_VERSO, -14, -0.05, 13, 32, 0.5))
    meno(o, [filettato("vite_paracalore", P(U_BORCHIE, C.y, C.z) + v * (FACCIA_BORCHIE + 1.5), v, -1, 10.3, 0) for v in BORCHIE])
    # Borchia per la staffa, saldata sul fianco del tubo d'uscita.
    t = VITE_STAFFA_TUBO
    fondi(o, cil(P(-t.x, FIANCO_STAFFA, t.z), DX, -20, 0, 9.5, 32, 0.4))
    vuoti = [pancia(s), tubo_cavo(uscita, 22 - s), giro([(0, -10), (22.6 - s, -10), (22.6 - s, 6), (0, 6)], uscita[-1], uscita[-2] - uscita[-1], 48)]
    vuoti += [tubo_cavo(linea(k, -50), r - s) for k in range(4)] + [passante(P(u, y, -73), IND, 4.4, -30, 20) for u, y in DADI_COLLETTORE]
    vuoti.append(filettato("vite_staffa_scarico", t, DX, 1, 15.8, 0.4))
    vuoti.append(filettato("sonda_lambda", SONDA, SONDA_VERSO, -1, 30, 1))
    vuoti.append(filettato("sonda_valle", SONDA_VALLE, SONDA_VALLE_VERSO, -1, 30, 1))
    meno(o, vuoti)
    if variante != "nuovo":
        sottrai(o, scatola(PORTO - 8, PORTO + 16, SCARICHI[2] - 9, SCARICHI[2] + 9, -91, -89.8, 0))
    ceramica = giro([(0, 76), (rc - s - 0.2, 76), (rc - s - 0.2, 156), (0, 156)], C, SU, 64)
    caldo = lambda c, n: c[0] > 160  # noqa: E731
    dipingi(o, "acciaio", ((0.40, 0.36, 0.31), 1.0, 0.45), ("bruno", ((0.33, 0.24, 0.17), 0.9, 0.5) if variante == "nuovo" else ((0.23, 0.13, 0.08), 0.6, 0.85), caldo))
    return pezzo(ID, [(o,), (ceramica, "ceramica", ((0.60, 0.55, 0.45), 0.0, 0.9))])


if __name__ == "__main__":
    genera(ID, crea)
