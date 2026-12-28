"""Sensore giri della ruota anteriore, senza cavo. z=0 = faccia della flangia che appoggia sul montante, punta verso -Z, spina verso +Z.

+X = orecchia della vite, -Y = lato che legge l'anello magnetico.
"""
import sys
from pathlib import Path

from shapely.geometry import Point, box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import chiudi, cilindro, estruso, fondi, materiale, rettangolo, rifinisci, sottrai, tornito, unisci, vesti  # noqa: E402

ID = "sensore_giri_ant"
TENUTA = -2.6  # z dell'anello verde


def lastra(area, z0, z1, smusso=0.0):
    return estruso("lastra", list(area.exterior.coords)[:-1], z0, z1, smusso)


def crea(variante="nuovo"):
    q = M.quote(ID)
    n, r, sf, dv = q["sonda"], q["diametro_sonda"] / 2, q["spessore_flangia"], q["distanza_vite"]
    alto, largo = q["lunghezza_totale"] - n, q["larghezza"]
    re = largo - q["altezza"] / 2 - dv  # l'ingombro di catalogo decide quanto e' tonda l'orecchia
    # gambo: grosso alla tenuta, magro in mezzo, testa quadra in punta
    corpo = tornito("gambo", [(0, -n + 9), (4.4, -n + 9), (4.5, -n + 9.2), (4.5, -34), (4.1, -32), (4.1, -14), (r, -11), (r, -4.0), (r - 1.4, -3.9), (r - 1.4, -1.3), (r, -1.2), (r, 0.5), (0, 0.5)], 48)
    for a, b in ((box(-1, -4.9, 1, 4.9), 0), (box(-4.9, -1, 4.9, 1), 0)):
        fondi(corpo, lastra(a, -33, -12.5))
    fondi(corpo, lastra(box(-4.1, -4.3, 4.1, 1.63).intersection(Point(0, 0).buffer(4.87, 13)), -n, -n + 12.3, 0.25))  # deve passare dal foro
    flangia = unary_union([Point(0, 0).buffer(q["altezza"] / 2, 32), Point(dv, 0).buffer(re, 32)]).convex_hull
    fondi(corpo, lastra(flangia, 0, sf, 0.5))
    ovale = unary_union([Point(-1.9, 0).buffer(4.3, 24), Point(1.9, 0).buffer(4.3, 24)]).convex_hull
    fondi(corpo, lastra(ovale, sf - 1, alto, 0.4))
    fondi(corpo, lastra(ovale.buffer(0.8), sf + 3, sf + 4.8, 0.2))
    fondi(corpo, lastra(box(-2, 4, 2, 6.2), alto - 7, alto - 4, 0.3))
    sottrai(corpo, lastra(ovale.buffer(-1.2), alto - 9, alto + 3))
    sottrai(corpo, cilindro((dv, 0, -3), (dv, 0, sf + 3), 4.3, 40, 0.1))
    boccola = tornito("boccola", [(3.2, 0.02), (4.25, 0.02), (4.25, sf - 0.02), (3.2, sf - 0.02)], 40)
    boccola.data.transform(M_trasla(dv))
    anello = tornito("anello", [(r - 1.35, TENUTA - 0.9), (r - 0.2, TENUTA - 1.1), (r + 0.35, TENUTA), (r - 0.2, TENUTA + 1.1), (r - 1.35, TENUTA + 0.9)], 48)
    sporco = variante == "sporco"
    pezzi = [(corpo, materiale("plastica", (0.028, 0.028, 0.03) if not sporco else (0.13, 0.115, 0.10), 0, 0.5 if not sporco else 0.95)),
             (boccola, materiale("zinco", *M.ZINCO)), (anello, materiale("tenuta", (0.02, 0.42, 0.22), 0, 0.5))]
    for x in (-1.7, 1.7):
        pezzi.append((estruso("contatto", rettangolo(x - 0.4, x + 0.4, -0.8, 0.8), alto - 9.4, alto - 2.5), materiale("contatti", (0.75, 0.70, 0.55), 1.0, 0.3) if x < 0 else pezzi[-1][1]))
    if sporco:  # limatura presa dal magnete, sulla faccia che legge
        baffi = tornito("limatura", [(0, 0), (2.8, 0), (3.6, 0.35), (2.2, 0.3), (1.6, 0.7), (0.7, 0.45), (0, 0.65)], 11)
        from mathutils import Euler
        from comune import posa
        pezzi.append((posa(baffi, (0.4, -4.34, -n + 5), Euler((1.5708, 0, 0))), materiale("limatura", (0.20, 0.19, 0.18), 0.9, 0.8)))
    for o, m in pezzi:
        vesti(o, m)
        chiudi(o)
    ogg = unisci([o for o, _ in pezzi], ID)
    rifinisci(ogg, 35)
    return ogg


def M_trasla(x):
    from mathutils import Matrix
    return Matrix.Translation((x * 0.001, 0, 0))


if __name__ == "__main__":
    M.genera(ID, crea)
