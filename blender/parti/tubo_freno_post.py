"""Flessibile del freno posteriore, disteso: femmina M10x1 a tutti e due i capi. z=0 = bocca sull'assale, +Z verso la scocca."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, crepe, fondi, materiale, rifinisci, sottrai, tornito, unisci, vesti  # noqa: E402
from minuteria import femmina, genera, quote  # noqa: E402
from tubo_freno_ant import esagono  # noqa: E402
from comune import posa  # noqa: E402
from mathutils import Euler  # noqa: E402

ID = "tubo_freno_post"
DENTRO = 9.1


def capo(q):
    """Raccordo con la bocca in z=0, il tubo verso +Z."""
    o = tornito("capo", [(0, 0), (8.0, 0), (8.4, 0.4), (8.4, 3.5), (7.0, 3.7), (7.0, 6.0), (8.4, 6.2), (8.4, 9), (7.4, 9.3), (7.4, 30), (0, 30)], 48)
    fondi(o, esagono(q["chiave"], 9.2, 16))
    # Le gole cadono sulle creste del raccordo, che entra di 9,1 mm con la prima cresta a 0,2 dalla punta.
    u = femmina(q["diametro_filetto"] / 2, q["passo_filetto"], -4, DENTRO + 3, 0.2)
    sottrai(o, posa(u, (0, 0, DENTRO), Euler((3.14159265, 0, 0))))
    return o


def crea(variante="nuovo"):
    q = quote(ID)
    n, r = q["lunghezza_totale"], q["diametro_esterno"] / 2
    a = capo(q)
    c = posa(capo(q), (0, 0, n), Euler((3.14159265, 0, 0)))
    passi = 60
    g = tornito("gomma", [(0, 29)] + [(r, 29 + (n - 58) * i / passi) for i in range(passi + 1)] + [(0, n - 29)], 32)
    vecchio = variante != "nuovo"
    if vecchio:
        col, nor = crepe("t_crepe_post", 43)
        for d in g.data.uv_layers.active.data:
            d.uv[1] /= 6
        vesti(g, materiale("gomma", (0.05, 0.05, 0.05), 0, 0.85, nor, col))
    else:
        vesti(g, materiale("gomma", (0.02, 0.02, 0.02), 0, 0.5))
    metallo = materiale("zinco", (0.45, 0.38, 0.30) if vecchio else (0.72, 0.71, 0.66), 1.0, 0.5 if vecchio else 0.28)
    for o in (a, c):
        vesti(o, metallo)
    for o in (a, c, g):
        chiudi(o)
    ogg = unisci([g, a, c], ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    genera(ID, crea)
