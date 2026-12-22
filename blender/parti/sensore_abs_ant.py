"""Sensore ABS anteriore con cavo disteso. z=0 = uscita del cavo, +Z verso il connettore; la sonda punta verso +X.

Il gioco piega il cavo con TuboFlessibile: servono anelli fitti lungo tutto il cavo.
"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, cilindro, estruso, fondi, materiale, posa, rifinisci, sottrai, tornito, unisci, vesti  # noqa: E402
from minuteria import genera, quote  # noqa: E402
from mathutils import Matrix  # noqa: E402
from shapely.geometry import Point  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ID = "sensore_abs_ant"
APPOGGIO = 13.0  # dall'asse del cavo alla faccia che tocca il montante
FLANGIA = 6.0
RIGIDO = 15.0    # primo tratto di cavo, dentro il corpo


def crea(variante="nuovo"):
    q = quote(ID)
    n, rc, g, z1 = q["lunghezza"], q["diametro_cavo"] / 2, q["posizione_gommino"], q["fine_guaina"]
    giro = Matrix(((0, 0, 1), (0, 1, 0), (-1, 0, 0))).to_quaternion()  # asse verso +X
    sagoma = unary_union([Point(0, 0).buffer(8.5, 24), Point(0, q["distanza_vite"]).buffer(7.5, 24)]).convex_hull
    corpo = posa(estruso("flangia", list(sagoma.exterior.coords)[:-1], APPOGGIO - FLANGIA, APPOGGIO, 0.6), (0, 0, 0), giro)
    fondi(corpo, cilindro((-6.5, 0, 0), (APPOGGIO - 1, 0, 0), 7.5, 40, 1))
    fondi(corpo, cilindro((0, 0, 0), (0, 0, RIGIDO), 5.2, 40, 0.8))
    fondi(corpo, cilindro((APPOGGIO - 1, 0, 0), (APPOGGIO + q["profondita_montaggio"], 0, 0), q["diametro_sonda"] / 2, 40, 0.5))
    sottrai(corpo, cilindro((0, q["distanza_vite"], 0), (30, q["distanza_vite"], 0), 3.25, 32, 0.1))
    sottrai(corpo, cilindro((0, 0, RIGIDO - 6), (0, 0, RIGIDO + 5), rc + 0.03, 32, 0.1))

    def liscio(a, b):
        k = round((b - a) / 3)
        return [(rc, a + (b - a) * i / k) for i in range(k + 1)]

    p = [(0, RIGIDO - 5.9)] + liscio(RIGIDO - 5.9, g - 7)
    p += [(6, g - 6.5), (6, g - 2), (4.2, g - 1.8), (4.2, g + 1.8), (6, g + 2), (6, g + 6.5)] + liscio(g + 7, z1 - 9)
    p += [(9, z1 - 8), (10, z1 - 3), (7, z1 - 2.8), (7, z1 - 0.2), (10, z1), (9, z1 + 4)] + liscio(z1 + 5, n - 31) + [(0, n - 31)]
    cavo = tornito("cavo", p, 24)
    spina = posa(estruso("spina", list(unary_union([Point(-4, 0).buffer(7, 16), Point(4, 0).buffer(7, 16)]).convex_hull.exterior.coords)[:-1], n - 32, n, 0.8), (0, 0, 0))
    sottrai(spina, tornito("sede", [(0, n - 34), (rc + 0.03, n - 34), (rc + 0.03, n - 30.9), (0, n - 30.9)], 24))
    sporco = variante == "sporco"
    pezzi = [(corpo, materiale("plastica", (0.028, 0.028, 0.03) if not sporco else (0.13, 0.115, 0.10), 0, 0.5 if not sporco else 0.95)), (cavo, materiale("cavo", (0.03, 0.03, 0.032), 0, 0.65)),
             (spina, materiale("connettore", (0.05, 0.05, 0.055), 0, 0.45))]
    if sporco:  # limatura attirata dal magnete
        punta = APPOGGIO + q["profondita_montaggio"]
        baffi = tornito("limatura", [(0, punta + 0.05), (3.3, punta + 0.05), (4.4, punta + 1.6), (2.4, punta + 1.3), (1.8, punta + 3), (0.8, punta + 1.8), (0, punta + 2.6)], 11)
        pezzi.append((posa(baffi, (0, 0, 0), giro), materiale("limatura", (0.20, 0.19, 0.18), 0.9, 0.8)))
    for o, m in pezzi:
        vesti(o, m)
        chiudi(o)
    ogg = unisci([o for o, _ in pezzi], ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    genera(ID, crea)
