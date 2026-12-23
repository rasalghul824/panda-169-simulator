"""Pompa acqua: corpo, alberino con puleggia dentata, girante dentro il basamento. Assi del motore."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, DX, GETTO, GIU, LAVORATO, LineString, MEZZO_CINGHIA, P, POMPA, VITI_POMPA_ACQUA, affinity, cil, dipingi, fetta, fondi, giro, meno, passante, pezzo, ruota_dentata  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "pompa_acqua"


def crea(variante="nuova"):
    q = quote(ID)
    o = giro([(0, 168.02), (45, 168.02), (45, 176.4), (44.4, 177), (22, 177), (16, 180), (15, 192.5), (0, 192.5)], POMPA, DX, 64)
    meno(o, [passante(P(u, 177, z), DX, 3.2, -5, 20) for u, z in VITI_POMPA_ACQUA] + [cil(POMPA, DX, 160, 200, 8.05, 48, 0.1), cil(P(80, 187, -72), GIU, -4, 20, 1.6, 16, 0)])
    centro = affinity.translate(ruota_dentata(1, int(q["denti"])), 95, -72)
    ruota = fetta(centro, MEZZO_CINGHIA - 12, MEZZO_CINGHIA + 12, 0)
    fondi(ruota, cil(POMPA, DX, 152.5, 200, 8, 48, 0.3))
    meno(ruota, [cil(POMPA, DX, 211, 230, 20, 48, 0.1)])
    rg = q["diametro_girante"] / 2
    girante = giro([(8.03, 163), (rg - 0.5, 163), (rg, 163.5), (rg, 164.5), (rg - 0.5, 165), (8.03, 165)], POMPA, DX, 64)
    for k in range(8):
        a0 = 2 * math.pi * k / 8
        curva_ = [(r * math.cos(a0 - (r - 10) * 0.022), r * math.sin(a0 - (r - 10) * 0.022)) for r in (10, 15, 20, 25, rg - 1)]
        fondi(girante, fetta(affinity.translate(LineString(curva_).buffer(0.9), 95, -72), 152, 164, 0.2))
    perde = variante != "nuova"
    colata = [("colata", ((0.55, 0.12, 0.22), 0.0, 0.35), lambda c, n: c[0] < 88 and abs(c[2] + 72) < 7 and c[1] > 176.9)] if perde else []
    dipingi(o, "alluminio", GETTO, *colata)
    return pezzo(ID, [(o,), (ruota, "puleggia", ACCIAIO_SCURO), (girante, "girante", LAVORATO if not perde else ((0.30, 0.19, 0.12), 0.6, 0.9))])


if __name__ == "__main__":
    genera(ID, crea)
