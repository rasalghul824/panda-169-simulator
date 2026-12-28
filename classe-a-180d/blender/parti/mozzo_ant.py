"""Mozzo con cuscinetto, avvitato al montante. z=0 = faccia su cui appoggia il disco, +Z = lato ruota."""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from shapely.geometry import Point
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import freno_ant as F  # noqa: E402
import minuteria as M  # noqa: E402
from comune import (arco, chiudi, cilindro, estruso, fondi, materiale, normale_tornitura, posa, rifinisci, sottrai, tornito,  # noqa: E402
                    unisci, vesti)

ID = "mozzo_ant"
FILE = (-47.6, -35.4)  # z delle due file di sfere


def incavo(cr, cz, r, bordo, verso):
    """Punti (r, z) della gola delle sfere in un anello che finisce a raggio `bordo`: verso 1 = pista interna, -1 = esterna."""
    a = math.degrees(math.acos((bordo - cr) / r))
    return arco(cr, cz, r, 360 - a, a, 14) if verso > 0 else arco(cr, cz, r, a, -a, 14)


def dentro(q, piste):
    """Quello che nel pezzo intero non si vede: sfere, gabbie, tenuta."""
    acciaio, plastica = materiale("sfere", (0.75, 0.75, 0.77), 1.0, 0.12), materiale("gabbia", (0.30, 0.24, 0.12), 0.0, 0.5)
    nera, pezzi, n, rs = bpy.data.materials["gomma"], [], int(q["sfere_per_fila"]), q["diametro_sfere"] / 2

    def palla(raggio, posto, nome):
        o = tornito(nome, [(raggio * math.sin(math.pi * i / 20) if 0 < i < 20 else 0, -raggio * math.cos(math.pi * i / 20)) for i in range(21)], 32)
        return posa(o, posto)

    for k, (rp, z) in enumerate(piste):
        gabbia = tornito("gabbia", [(rp - 0.85, z - 5.8), (rp + 0.5, z - 5.8), (rp + 0.5, z + 5.8), (rp - 0.85, z + 5.8)], 128)
        for i in range(n):
            g = 360 / n * (i + k / 2)
            posto = (*giro(rp, g), z)
            sottrai(gabbia, palla(rs + 0.12, posto, "alveolo"))
            o = palla(rs, posto, "sfera")
            o["gradi"] = g
            vesti(o, acciaio)
            pezzi.append(o)
        vesti(gabbia, plastica)
        pezzi.append(gabbia)
    tenuta = tornito("tenuta", [(36.3, -23.3), (38.3, -23.0), (38.8, -21.2), (36.8, -21.2)], 96)
    vesti(tenuta, nera)
    return [*pezzi, tenuta]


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
    vecchio = variante in ("arrugginito", "rumoroso")
    nor = normale_tornitura("n_mozzo", 0.07, 7)
    corpo = materiale("tornito", (0.35, 0.22, 0.15) if vecchio else (0.62, 0.62, 0.63), 0.3 if vecchio else 1.0, 0.8 if vecchio else 0.33, nor)
    lucido = materiale("lavorato", (0.32, 0.22, 0.17) if vecchio else (0.5, 0.5, 0.51), 0.8, 0.45)
    fusione = materiale("forgiato", (0.2, 0.13, 0.09) if vecchio else (0.35, 0.35, 0.36), 0.6, 0.6)
    ri = q["diametro_scanalato_min"] / 2 - 1
    spaccato = variante == "spaccato"
    piste = [(q["raggio_sfere"], z) for z in FILE] if spaccato else []  # gole delle sfere, solo dove si vedono
    gola = q["diametro_sfere"] / 2 + 0.05

    # Flangia che gira col disco, col suo anello interno.
    gira = tornito("gira", [(ri, fondo), (30, fondo), (31, fondo + 1), *[p for c in piste for p in incavo(*c, gola, 31.0, 1)], (31, -s - 18), (36, -s - 12), (38, -s - 2), (40, -s), (rf - 0.8, -s), (rf, -s + 0.8), (rf, -0.8), (rf - 0.8, 0),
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
    fermo = tornito("fermo", [(33.0, fondo + 5), (re - 1.2, fondo + 5), (re, fondo + 6.2), (re, faccia + 4), (44, faccia + 5), (44, -s - 2.5), (41, -s - 2.5), (38.6, -s - 11), (33.0, -s - 18), *[p for c in reversed(piste) for p in incavo(*c, gola, 33.0, -1)]], 96)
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
    pezzi = [gira, fermo, abs_]
    if variante == "rumoroso":  # grasso e ruggine spinti fuori dalla tenuta
        orlo = [giro(45.6 + 0.8 * math.sin(math.radians(3 * g + 20)) + 0.6 * math.sin(math.radians(7 * g)) + 0.3 * math.sin(math.radians(17 * g)), g) for g in range(0, 360, 3)]
        cola = estruso("cola", orlo, -s - 8.6, -s - 3.4, 0.9)
        sottrai(cola, cilindro((0, 0, -s - 12), (0, 0, -s), 43.6, 96, 0.1))
        vesti(cola, materiale("colatura", (0.20, 0.08, 0.03), 0.0, 0.3))
        pezzi.append(cola)
    if spaccato:
        pezzi += dentro(q, piste)
        rosso = materiale("taglio", (0.55, 0.03, 0.02), 0.0, 0.5)
        for o, (g0, g1) in zip(pezzi, [(228, 276), *[(222, 306)] * (len(pezzi) - 1)]):
            if o.name.startswith("sfera"):
                continue
            u = estruso("spicchio", [(0, 0), *[giro(140, g) for g in np.linspace(g0, g1, 9)]], fondo - 20, 60)
            vesti(u, rosso)
            sottrai(o, u)
        pezzi = [o for o in pezzi if not (o.name.startswith("sfera") and 228 < o["gradi"] % 360 < 276)]
    for o in pezzi:
        chiudi(o)
    ogg = unisci(pezzi, ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
