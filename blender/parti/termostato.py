"""Corpo del termostato sul lato cambio della testata, con i bocchettoni. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import bocchettone  # noqa: E402
from motore import BOCCA_CALDA, BOCCA_CALDA_LUNGA, BOCCA_CALDA_VERSO, GETTO, IND, K36, K36_VERSO, P, Point, RAME, SOTTO_TESTA, SX, affinity, box, cil, fetta, fondi, foro, giro, meno, pezzo  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "termostato"


def crea(variante="nuovo"):
    q = quote(ID)
    r, C = q["diametro_bocchettone"] / 2, P(SOTTO_TESTA + 32, 0, 30)
    o = fetta(affinity.translate(Point(0, 0).buffer(20, 32).union(box(-20, -22, 20, 26)).buffer(-4).buffer(4), -C.x, C.z), -176, -167.55, 0.6)
    fondi(o, giro([(0, 174), (24, 174), (24, 214), (18, 222), (0, 222)], C, SX, 48))
    bocche = [(C + SX * 200, IND, 62), (BOCCA_CALDA, BOCCA_CALDA_VERSO, BOCCA_CALDA_LUNGA)]   # riscaldamento, radiatore
    for p, v, n in bocche:
        fondi(o, giro(bocchettone(2 * r, n), p, v, 40))
    fondi(o, cil(K36, K36_VERSO, -10, 0, 12, 48, 0.5))      # borchia del sensore di temperatura
    vuoti = [giro([(0, 160), (13, 160), (13, 178), (20, 181), (20, 212), (0, 216)], C, SX, 48)] + [cil(p, v, 0, n + 5, r - 2.8, 40, 0.1) for p, v, n in bocche]
    meno(o, vuoti)
    meno(o, [foro(quote("sensore_temperatura"), K36, K36_VERSO, 12)])
    valvola = giro([(0, 184), (6, 184), (6, 200), (14, 201), (14, 203), (0, 203)], C, SX, 48)
    return pezzo(ID, [(o, "alluminio", GETTO), (valvola, "valvola", RAME if variante == "nuovo" else ((0.20, 0.22, 0.15), 0.4, 0.9))])


if __name__ == "__main__":
    genera(ID, crea)
