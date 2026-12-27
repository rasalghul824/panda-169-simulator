"""Mozzo con cuscinetto, avvitato al montante. z=0 = faccia su cui appoggia il disco, +Z = lato ruota."""
import math
import sys
from pathlib import Path

from shapely.geometry import Point
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import freno_ant as F  # noqa: E402
import minuteria as M  # noqa: E402
from comune import (chiudi, cilindro, estruso, fondi, materiale, normale_tornitura, posa, rifinisci, sottrai, tornito,  # noqa: E402
                    unisci, vesti)

ID = "mozzo_ant"


def giro(raggio, gradi):
    a = math.radians(gradi)
    return raggio * math.cos(a), raggio * math.sin(a)


def angoli_viti(q):
    a = q["angolo_viti"]
    return [a, 180 - a, 180 + a, -a]


def scanalato(q):
    n, re, ri = int(q["denti_scanalato"]), q["diametro_scanalato_max"] / 2, q["diametro_scanalato_min"] / 2
    return [giro(r, 360 / n * (i + f)) for i in range(n) for f, r in ((-0.34, ri), (-0.17, re), (0.17, re), (0.34, ri))]


def crea(variante="nuovo"):
    q = M.quote(ID)
    s, h, rf, rc = q["spessore_flangia"], q["altezza_centraggio"], q["diametro_flangia"] / 2, q["diametro_centraggio"] / 2 - 0.05
    fondo, faccia = h - q["larghezza"], M.quote("montante_ant")["faccia_mozzo"] - F.POSTI["mozzo"]  # dove appoggia sul montante
    vecchio = variante != "nuovo"
    nor = normale_tornitura("n_mozzo", 0.07, 7)
    corpo = materiale("tornito", (0.35, 0.22, 0.15) if vecchio else (0.62, 0.62, 0.63), 0.3 if vecchio else 1.0, 0.8 if vecchio else 0.33, nor)
    lucido = materiale("lavorato", (0.32, 0.22, 0.17) if vecchio else (0.5, 0.5, 0.51), 0.8, 0.45)
    fusione = materiale("forgiato", (0.2, 0.13, 0.09) if vecchio else (0.35, 0.35, 0.36), 0.6, 0.6)
    ri = q["diametro_scanalato_min"] / 2 - 1

    # Flangia che gira col disco, col suo anello interno.
    gira = tornito("gira", [(ri, fondo), (30, fondo), (31, fondo + 1), (31, -s - 18), (36, -s - 12), (38, -s - 2), (40, -s), (rf - 0.8, -s), (rf, -s + 0.8), (rf, -0.8), (rf - 0.8, 0),
                            (rc + 0.8, 0), (rc, -0.4), (rc, 8.3), (rc - 0.3, 8.8), (rc - 0.3, h - 2.5), (rc - 2.5, h), (27, h), (25, h - 2), (25, -4), (22, -8), (ri, -8)], 128)
    vesti(gira, corpo)

    def taglia(o, u, m=lucido):
        vesti(u, m)
        sottrai(o, u)

    taglia(gira, estruso("scanalato", scanalato(q), fondo - 5, 5))
    ip = q["interasse_fori"] / 2
    for i in range(int(q["numero_fori_ruota"])):
        taglia(gira, posa(M.femmina(q["diametro_filetto_ruota"] / 2 + 0.1, q["passo_filetto_ruota"], -s - 4, 4, 0.5), (*giro(ip, 72 * i), 0)))
    v = M.quote("vite_disco_ant")
    cresta = M.quote("disco_freno_ant")["spessore_flangia"] - F.POSTI["incasso_vite_disco"] - v["lunghezza"] + M.FASE
    taglia(gira, posa(M.femmina(v["diametro_filetto"] / 2 + 0.1, v["passo_filetto"], -s - 4, 4, cresta), (*giro(ip, q["angolo_vite_disco"]), 0)))

    # Anello esterno fermo, avvitato al montante.
    re, rv = q["diametro_corpo"] / 2, q["raggio_viti"]
    fermo = tornito("fermo", [(33.0, fondo + 5), (re - 1.2, fondo + 5), (re, fondo + 6.2), (re, faccia + 4), (44, faccia + 5), (44, -s - 2.5), (41, -s - 2.5), (38.6, -s - 11), (33.0, -s - 18)], 96)
    piastra = unary_union([Point(0, 0).buffer(51, 64), *[Point(*giro(rv, g)).buffer(12.6, 32).union(Point(*giro(40, g)).buffer(18, 32)).convex_hull for g in angoli_viti(q)]])
    piastra = estruso("piastra", list(piastra.buffer(4, 16).buffer(-4, 16).exterior.coords)[:-1], faccia, faccia + 12, 0.8)
    sottrai(piastra, cilindro((0, 0, faccia - 5), (0, 0, faccia + 20), 43, 96, 0.1))
    fondi(fermo, piastra)
    vesti(fermo, fusione)
    w = M.quote("vite_mozzo_ant")
    cresta = F.POSTI["vite_mozzo_z"] - F.POSTI["mozzo"] + w["lunghezza"] - M.FASE
    for g in angoli_viti(q):
        taglia(fermo, posa(M.femmina(w["diametro_filetto"] / 2 + 0.1, w["passo_filetto"], faccia - 4, faccia + 15, cresta), (*giro(rv, g), 0)))
    # Anello magnetico del sensore giri, sul fondo.
    abs_ = tornito("abs", [(31.1, fondo + 0.6), (re - 4, fondo + 0.6), (re - 3, fondo + 1.6), (re - 3, fondo + 4.4), (31.1, fondo + 4.4)], 96)
    vesti(abs_, materiale("gomma", (0.02, 0.02, 0.02), 0.0, 0.5))
    for o in (gira, fermo, abs_):
        chiudi(o)
    ogg = unisci([gira, fermo, abs_], ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
