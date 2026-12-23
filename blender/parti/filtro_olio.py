"""Filtro olio avvitato. z=0 = faccia d'appoggio, corpo verso +Z."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import GOMMA, pezzo, posa, sottrai  # noqa: E402
from comune import tornito  # noqa: E402
from minuteria import FASE, femmina, genera, quote  # noqa: E402

ID = "filtro_olio"


def crea(variante="nuovo"):
    q = quote(ID)
    r, h = q["diametro"] / 2, q["altezza"]
    corpo = tornito("filtro", [(0, 3), (31, 3), (32, 1.2), (r - 1, 1.2), (r, 2.5), (r, h - 9), (r - 2, h - 4), (r - 9, h), (0, h)], 96)
    for k in range(14):
        a = 2 * math.pi * k / 14
        sottrai(corpo, posa(tornito("presa", [(0, 0), (3.2, 0), (3.2, 30), (0, 30)], 12), ((r + 1) * math.cos(a), (r + 1) * math.sin(a), h - 18)))
    sottrai(corpo, tornito("cavo", [(0, 5.2), (27, 5.2), (27, 40), (0, 40)], 48))
    sottrai(corpo, femmina(q["diametro_filetto"] / 2, q["passo_filetto"], -2, 9, FASE + 2))
    for k in range(6):
        a = 2 * math.pi * k / 6
        sottrai(corpo, posa(tornito("foro", [(0, -4), (2.5, -4), (2.5, 10), (0, 10)], 16), (18.5 * math.cos(a), 18.5 * math.sin(a), 0)))
    guarnizione = tornito("guarnizione", [(27.5, 0.02), (31.5, 0.02), (31.4, 1.1), (30.9, 2.9), (27.5, 2.9)], 64)
    return pezzo(ID, [(corpo, "lamiera", ((0.10, 0.16, 0.28), 0.3, 0.4) if variante == "nuovo" else ((0.22, 0.19, 0.15), 0.3, 0.8)), (guarnizione, "gomma", GOMMA)])


if __name__ == "__main__":
    genera(ID, crea)
