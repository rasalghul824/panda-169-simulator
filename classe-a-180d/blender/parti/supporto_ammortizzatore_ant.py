"""Supporto dell'ammortizzatore: getto d'alluminio con tre orecchie filettate, tazza per il tampone, gomma e bussola.

z=0 = spallamento dello stelo, ed e' anche la faccia che tocca il duomo. +X = lato ruota.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import minuteria as M  # noqa: E402
from comune import chiudi, come_fusione, estruso, fondi, materiale, normale_grana, posa, rifinisci, sottrai, tornito, unisci, uv_cubica, vesti  # noqa: E402
from shapely.geometry import Point  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ID = "supporto_ammortizzatore_ant"
CIMA = 14.0       # quanto il centro sporge sopra la faccia, dentro il foro del duomo
SOTTO = -8.0      # faccia bassa: ci appoggia il cuscinetto
SOFFITTO = -12.0  # fondo della tazza: ci appoggia il tampone


def raggio_fori(q):
    """Cerchio che passa per i tre fori: due lati lunghi e uno corto."""
    a, b = q["interasse_fori_corto"], q["interasse_fori_lungo"]
    return b * b / (2 * math.sqrt(b * b - a * a / 4))


def fori(q):
    """Centri dei tre fori (x, y). Quello da solo sta verso l'interno dell'auto: stimato."""
    r = raggio_fori(q)
    g = 180 - math.degrees(math.asin(q["interasse_fori_corto"] / 2 / r))
    return [(-r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in (0, g, -g)]


def cresta_vite():
    """Dove cadono le creste della vite del duomo, avvitata da sopra la lamiera."""
    return M.quote("duomo_ant")["spessore"] - M.quote("vite_duomo_ant")["lunghezza"] + M.FASE


def crea(variante="nuovo"):
    q = M.quote(ID)
    rt, re, rb, rf = q["diametro_tazza"] / 2, q["esterno_tazza"] / 2, q["diametro_bussola"] / 2, q["diametro_foro"] / 2
    fondo, buchi = CIMA - q["altezza"], fori(q)
    ro = (q["lunghezza"] - (max(x for x, _ in buchi) - min(x for x, _ in buchi))) / 2  # l'ingombro di catalogo dice quanto sono larghe le orecchie
    area = unary_union([Point(0, 0).buffer(65, 64), *[Point(*c).buffer(ro, 48) for c in buchi]]).buffer(12, 24).buffer(-12, 24)
    getto = estruso("piastra", list(area.exterior.coords)[:-1], SOTTO + 0.8, 0.8)
    fondi(getto, estruso("orlo", list(area.exterior.coords)[:-1], SOTTO - 3.5, 0.5))
    sottrai(getto, tornito("sotto", [(0, -30), (61.5, -30), (61.5, SOTTO + 0.8), (0, SOTTO + 0.8)], 96))
    scarico = area.buffer(-5).difference(unary_union([Point(0, 0).buffer(66, 48), *[Point(*c).buffer(12.5, 32) for c in buchi]]))
    scarico = scarico.buffer(-1).buffer(1)
    for g in getattr(scarico, "geoms", [scarico]):
        if g.area > 60:
            sottrai(getto, estruso("scarico", list(g.exterior.coords)[:-1], -20, -3.6))
    for x, y in buchi:
        fondi(getto, posa(tornito("bugna", [(0, -14.5), (10.5, -14.5), (12, -13), (12, -2), (0, -2)], 48), (x, y, 0)))
    fondi(getto, tornito("tazza", [(rt - 1.2, fondo - 1.0), (re + 0.5, fondo - 1.0), (re + 0.5, SOTTO + 4), (56, SOTTO + 4), (56, 0.4), (49, 1.2), (37, 9.5), (32, CIMA + 1), (24, CIMA + 1), (24, SOFFITTO - 1), (rt - 1.2, SOFFITTO - 1)], 128))
    come_fusione(getto, 1.1, 7, 30000)
    vecchio = variante != "nuovo"
    vesti(getto, materiale("fusione", (0.4, 0.39, 0.37) if vecchio else (0.65, 0.65, 0.66), 0.8, 0.55, normale_grana("n_fusione", 0.10, 18)))
    lucido = materiale("lavorato", (0.5, 0.49, 0.47) if vecchio else (0.75, 0.75, 0.76), 1.0, 0.35)

    def taglia(u):
        vesti(u, lucido)
        sottrai(getto, u)

    taglia(tornito("faccia", [(0, CIMA), (90, CIMA), (90, 40), (0, 40)], 96))
    taglia(tornito("piano", [(57, 0), (130, 0), (130, 30), (57, 30)], 128))  # le orecchie, dove appoggia il duomo
    taglia(tornito("interno", [(0, fondo - 9), (rt, fondo - 9), (rt, SOFFITTO), (26, SOFFITTO), (24.5, SOFFITTO + 2), (24.5, CIMA - 1.5), (26, CIMA + 5), (0, CIMA + 5)], 128))
    taglia(tornito("collo", [(re, fondo - 9), (62, fondo - 9), (62, SOTTO), (re, SOTTO)], 128))  # sede del cuscinetto
    taglia(tornito("bordo", [(rt - 5, fondo - 9), (re + 5, fondo - 9), (re + 5, fondo), (rt - 5, fondo)], 128))
    for x, y in buchi:  # inserti d'acciaio
        taglia(posa(tornito("sede", [(0, -20), (8, -20), (8, 20), (0, 20)], 48), (x, y, 0)))
    inserti = []
    ferro = materiale("acciaio", (0.55, 0.54, 0.52) if not vecchio else (0.34, 0.24, 0.17), 1.0, 0.4)
    for x, y in buchi:
        o = tornito("inserto", [(0, -14.4), (7.4, -14.4), (7.97, -13.8), (7.97, -0.6), (7.4, -0.05), (0, -0.05)], 48)
        sottrai(o, M.femmina(q["diametro_filetto"] / 2 + 0.1, q["passo_filetto"], -19, 8, cresta_vite()))
        inserti.append(posa(o, (x, y, 0)))
    giu = 5.0 if variante == "ceduto" else 0.0  # la gomma ha ceduto: la bussola resta sullo stelo, il getto gli scende attorno
    zb = q["altezza_bussola"]
    bussola = tornito("bussola", [(rf, 0), (rb - 0.6, 0), (rb, 0.6), (rb, zb - 0.6), (rb - 0.6, zb), (rf, zb)], 64)
    gomma = tornito("gomma", [(rb + 0.03, 1.5), (rb + 1.5, -3 - giu / 3), (18, SOFFITTO + 1.5), (20, SOFFITTO + 0.05), (24.47, SOFFITTO + 0.05), (24.47, CIMA - 1.8), (22.5, CIMA - 0.6), (19, CIMA - 3 - giu), (rb + 1.2, zb - 1.5), (rb + 0.03, zb - 1)], 96)
    vesti(gomma, materiale("gomma", (0.022, 0.022, 0.024) if not vecchio else (0.1, 0.1, 0.09), 0, 0.6))
    for o in (bussola, *inserti):
        vesti(o, ferro)
    pezzi = [getto, gomma, bussola, *inserti]
    for o in pezzi:
        chiudi(o)
    uv_cubica(getto)
    ogg = unisci(pezzi, ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
