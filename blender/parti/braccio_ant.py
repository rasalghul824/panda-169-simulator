"""Braccio oscillante destro con testa sferica e boccole. Origine: centro della sfera, braccio orizzontale.

-X = alto, +Y = avanti, +Z = lato ruota. Perno e cuffia hanno materiali propri: il gioco li inclina attorno alla sfera.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, cilindro, come_fusione, estruso, fondi, materiale, normale_grana, posa, rifinisci, ruggine, sottrai, tornito, unisci, uv_cubica, vesti  # noqa: E402
from minuteria import fascia, genera, quote, sfera  # noqa: E402
from mathutils import Euler, Matrix  # noqa: E402
from shapely.geometry import Point  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ID = "braccio_ant"
PUNTA_PERNO = -54.0  # il foro cieco del montante finisce a -54,7
SU = Matrix(((0, 0, -1), (0, 1, 0), (1, 0, 0))).to_quaternion()  # asse del tornito verso l'alto


def tondo(y, z, r):
    return Point(y, z).buffer(r, 24)


def pianta(q):
    L, B = -q["lunghezza"], -q["interasse_boccole"]
    trave = unary_union([tondo(0, 0, 25), tondo(0, -110, 25)]).convex_hull.union(unary_union([tondo(0, -110, 25), tondo(0, L, 19)]).convex_hull)
    # L'ultimo tratto arriva dritto da fuori: ai lati della boccola ci sono le due piastre della culla.
    ginocchio = tondo(B + 2, L + 34, 18)
    gamba = unary_union([tondo(-8, -105, 24), ginocchio]).convex_hull.union(unary_union([ginocchio, tondo(B, L, 19)]).convex_hull)
    return trave.union(gamba).buffer(14).buffer(-28).buffer(14)


def crea(variante="nuovo"):
    q = quote(ID)
    L, B, h, a = -q["lunghezza"], -q["interasse_boccole"], q["altezza_bordo"] / 2, q["spessore_anima"] / 2
    area = pianta(q)
    corpo = fascia(area, "x", -h, h)
    # Anima sottile tra i bordi, con due nervature: come nella foto della guida.
    vuoto = area.buffer(-7).difference(unary_union([tondo(0, 0, 31), tondo(0, L, 27), tondo(B, L, 32), tondo(-5, -110, 9)]))
    for zona in getattr(vuoto, "geoms", [vuoto]):
        if zona.area > 200:
            for s in (-1, 1):
                sottrai(corpo, fascia(zona.simplify(0.3), "x", min(s * a, s * 40), max(s * a, s * 40)))
    rs, rb1, rb2 = q["diametro_scodella"] / 2, q["diametro_boccola_anteriore"] / 2, q["diametro_boccola_posteriore"] / 2
    fondi(corpo, cilindro((-14, 0, 0), (19, 0, 0), rs, 64, 1.5))
    fondi(corpo, cilindro((0, -21, L), (0, 21, L), rb1 + 5.5, 64, 1.5))
    fondi(corpo, cilindro((0, B - 21, L), (0, B + 21, L), rb2 + 6, 64, 1.5))
    come_fusione(corpo, 1.4, 4, 14000)
    vecchio = variante == "usurato"
    if vecchio:
        uv_cubica(corpo, 60)
        ghisa = materiale("ghisa", (0.3, 0.2, 0.13), 0.2, 0.9, immagine=ruggine("t_braccio", (0.10, 0.09, 0.085), (0.32, 0.17, 0.10), 0.5, 321))
    else:
        ghisa = materiale("ghisa", (0.035, 0.035, 0.037), 0.1, 0.5, normale_grana("n_braccio", 0.1, 32))
    vesti(corpo, ghisa)

    def taglia(u):
        vesti(u, ghisa)
        sottrai(corpo, u)

    taglia(cilindro((0, -24, L), (0, 24, L), rb1, 64, 0.1))
    taglia(cilindro((0, B - 24, L), (0, B + 24, L), rb2, 64, 0.1))
    rc = q["diametro_sfera"] / 2
    taglia(posa(tornito("sede", [(0, -14.2), (rc + 0.7, -14.2), (rc + 0.7, 13), (rc + 2.2, 40), (0, 40)], 64), (0, 0, 0), SU))
    taglia(cilindro((19, 0, 0), (40, 0, 0), rs + 4, 64, 0.1))
    chiudi(corpo)
    uv_cubica(corpo, 60)
    gomma, canotti = [], []
    lb = q["lunghezza_boccola"] / 2
    for y, r, foro in ((0, rb1, q["diametro_foro_anteriore"]), (B, rb2, q["diametro_foro_posteriore"])):
        ri = foro / 2 + 3
        tubo = tornito("canotto", [(foro / 2, -lb), (ri, -lb), (ri, lb), (foro / 2, lb)], 48)
        anello = tornito("gomma", [(ri + 0.03, -23), (r - 3, -23), (r - 0.03, -20), (r - 0.03, 20), (r - 3, 23), (ri + 0.03, 23)], 64)
        for o, l in ((tubo, canotti), (anello, gomma)):
            l.append(posa(o, (0, y, L), Euler((math.radians(90), 0, 0))))
    rp = q["diametro_perno"] / 2 - 0.02
    perno = tornito("perno", [*sfera(rc, 58), (rp - 0.5, 14.5), (rp - 0.5, 20), (rp, 21), (rp, -PUNTA_PERNO - 1.5), (rp - 1.5, -PUNTA_PERNO), (0, -PUNTA_PERNO)], 64)
    posa(perno, (0, 0, 0), SU)
    cuffia = tornito("cuffia", [(rp + 0.05, 23.5), (rp + 0.05, 21.2), (rc - 0.5, 19.2), (rc + 2, 17.6), (rc + 4.6, 17.6), (rc + 5, 18.8), (rc + 2.5, 21.5), (rp + 2.5, 23.5)], 64)
    posa(cuffia, (0, 0, 0), SU)
    if vecchio:
        sottrai(cuffia, posa(estruso("taglio", [(-7, -9), (0, -5), (6, -9), (8, 9), (1, 4), (-6, 8)], 0, 40), (-18, 0, 0), Euler((math.radians(70), 0, 0))))
    ferro = ((0.60, 0.60, 0.61), 1.0, 0.3) if not vecchio else ((0.33, 0.24, 0.18), 0.6, 0.6)
    nero = ((0.025, 0.025, 0.027), 0, 0.6) if not vecchio else ((0.09, 0.085, 0.08), 0, 0.9)
    tutti = [corpo]
    for oggetti, m in ((gomma, materiale("gomma", *nero)), (canotti, materiale("canotti", *ferro)), ([perno], materiale("perno", *ferro)), ([cuffia], materiale("cuffia", *nero))):
        for o in oggetti:
            vesti(o, m)
            chiudi(o)
            tutti.append(o)
    ogg = unisci(tutti, ID)
    rifinisci(ogg, 40)
    return ogg


if __name__ == "__main__":
    genera(ID, crea)
