"""Testina dello sterzo destra. Origine: centro della sfera. +X = basso (perno), -Z = verso il centro auto (tirante)."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, cilindro, come_fusione, estruso, fondi, materiale, posa, rifinisci, ruggine, sottrai, tornito, unisci, uv_cubica, vesti  # noqa: E402
from minuteria import FASE, femmina, filetto, genera, quote, sfera  # noqa: E402
from mathutils import Euler, Matrix  # noqa: E402

ID = "testina_sterzo_ant"
GIU = Matrix(((0, 0, 1), (0, 1, 0), (-1, 0, 0))).to_quaternion()
OCCHIO = 21.2  # spessore del montante attorno al cono
SPORGE = 12.0  # filetto sotto il montante
PRESA = 20.0   # tirante avvitato nella testina: da punta a punta dei tiranti devono restare 990 mm
CRESTA = 1.0   # cresta del tirante, dalla sua punta


def crea(variante="nuova"):
    q = quote(ID)
    L, rg, rs, rb, h = q["lunghezza"], q["diametro_gambo"] / 2, q["diametro_scodella"] / 2, q["diametro_sfera"] / 2, q["altezza_sfera"]
    corpo = cilindro((-14, 0, 0), (10, 0, 0), rs, 64, 3)
    fondi(corpo, cilindro((-1, 0, -8), (-1, 0, -L + 30), rg - 1.5, 48, 1))
    fondi(corpo, cilindro((0, 0, -L + 50), (0, 0, -L), rg, 48, 1))
    come_fusione(corpo, 0.9, 4, 7000)
    esa = 24 / math.sqrt(3)
    fondi(corpo, posa(tornito("piani", [(0, -L + 0.02), (esa - 1, -L + 0.02), (esa, -L + 1), (esa, -L + 11), (esa - 1, -L + 12), (0, -L + 12)], 6), (0, 0, 0)))
    vecchia = variante == "usurata"
    if vecchia:
        uv_cubica(corpo, 40)
        m = materiale("fusione", (0.3, 0.2, 0.13), 0.3, 0.85, immagine=ruggine("t_testina", (0.36, 0.33, 0.30), (0.33, 0.18, 0.10), 0.6, 331))
    else:
        m = materiale("fusione", (0.42, 0.42, 0.43), 1.0, 0.45)
    vesti(corpo, m)

    def taglia(u):
        vesti(u, m)
        sottrai(corpo, u)

    taglia(cilindro((0, 0, -L - 10), (0, 0, -L), rs + 8, 48, 0.1))
    rt, pt = q["diametro_filetto_tirante"] / 2, q["passo_filetto_tirante"]
    taglia(femmina(rt, pt, -L - 4, -L + 46, -L + PRESA - CRESTA))
    taglia(posa(tornito("sede", [(0, -11.7), (rb + 0.5, -11.7), (rb + 0.5, 20), (0, 20)], 64), (0, 0, 0), GIU))
    chiudi(corpo)
    uv_cubica(corpo, 40)
    # Perno: sfera, collo, cono 1/6 e filetto.
    fine, k = h + OCCHIO, 1 / (2 * q["conicita"])
    rc = q["diametro_cono"] / 2 - 0.02
    r, p = q["diametro_filetto"] / 2, q["passo_filetto"]
    punta = fine + SPORGE
    perno = tornito("perno", [*sfera(rb, 52), (rc + OCCHIO * k - 0.6, 11.5), (rc + OCCHIO * k - 0.6, h - 1.5), (rc + (OCCHIO + 0.5) * k, h - 0.5),
                              (rc + 1.5 * k, fine - 1.5), (r - 0.9, fine - 1.2), *filetto(r, p, fine - 0.5, punta - 0.3, punta - FASE), (r - 1.1, punta), (0, punta)], 64)
    posa(perno, (0, 0, 0), GIU)
    rk = rc + OCCHIO * k
    cuffia = tornito("cuffia", [(rk + 0.05, h - 0.6), (rk + 0.05, h - 1.8), (rb - 0.5, 13.6), (rb + 0.5, 12.8), (rs - 1.5, 12.8), (rs - 1, 13.6), (rs - 3, 15.4), (rk + 3, h - 0.6)], 64)
    posa(cuffia, (0, 0, 0), GIU)
    if vecchia:
        sottrai(cuffia, posa(estruso("taglio", [(-5, -3), (0, -1), (6, -4), (7, 3), (0, 2), (-6, 4)], 0, 40), (13.5, 0, 0), Euler((0, 0, 0))))
    ferro = ((0.60, 0.60, 0.61), 1.0, 0.3) if not vecchia else ((0.33, 0.24, 0.18), 0.6, 0.6)
    nero = ((0.025, 0.025, 0.027), 0, 0.6) if not vecchia else ((0.09, 0.085, 0.08), 0, 0.9)
    for o, mm in ((perno, materiale("perno", *ferro)), (cuffia, materiale("cuffia", *nero))):
        vesti(o, mm)
        chiudi(o)
    ogg = unisci([corpo, perno, cuffia], ID)
    rifinisci(ogg, 40)
    return ogg


if __name__ == "__main__":
    genera(ID, crea)
