"""Mozzo posteriore con cuscinetto, per il ponte torcente. Non porta il moto: il perno e' pieno, dietro e' chiuso da un coperchio con la torretta del sensore giri.

z=0 = faccia su cui appoggia il disco, +Z = lato ruota. Schema (due flange, due file di sfere, anello magnetico dietro) dal disegno di FAG; misure in scheda.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from shapely.geometry import Point
from shapely.ops import unary_union

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import freno_post as R  # noqa: E402
import minuteria as M  # noqa: E402
from comune import chiudi, cilindro, estruso, fondi, materiale, normale_tornitura, posa, rifinisci, sottrai, tornito, unisci, vesti  # noqa: E402
from mozzo_ant import incavo  # noqa: E402  (la gola delle sfere e' la stessa forma)

ID = "mozzo_post"
FILE = (-61.0, -31.0)          # z delle due file di sfere
BORDI = (28.5, 34.5)           # raggi dell'anello che gira e di quello fermo, dove stanno le gole
ANELLO = (28.6, 36.5, -76.5)   # anello magnetico: raggi e faccia che guarda il sensore


def contorno(area):
    return list(area.exterior.coords)[:-1]


def dentro(q):
    """Quello che nel pezzo intero non si vede: sfere, gabbie, tenuta davanti."""
    acciaio, plastica = materiale("sfere", (0.75, 0.75, 0.77), 1.0, 0.12), materiale("gabbia", (0.30, 0.24, 0.12), 0.0, 0.5)
    pezzi, n, rs, rp = [], int(q["sfere_per_fila"]), q["diametro_sfere"] / 2, q["raggio_sfere"]

    def palla(raggio, posto, nome):
        return posa(tornito(nome, [(raggio * math.sin(math.pi * i / 20) if 0 < i < 20 else 0, -raggio * math.cos(math.pi * i / 20)) for i in range(21)], 32), posto)

    for k, z in enumerate(FILE):
        gabbia = tornito("gabbia", [(rp - 0.9, z - 7.0), (rp + 0.6, z - 7.0), (rp + 0.6, z + 7.0), (rp - 0.9, z + 7.0)], 128)
        for i in range(n):
            g = 360 / n * (i + k / 2)
            posto = (*R.giro(rp, g), z)
            sottrai(gabbia, palla(rs + 0.12, posto, "alveolo"))
            o = palla(rs, posto, "sfera")
            o["gradi"] = g
            vesti(o, acciaio)
            pezzi.append(o)
        vesti(gabbia, plastica)
        pezzi.append(gabbia)
    tenuta = tornito("tenuta", [(36.2, -15.4), (39.6, -15.4), (39.6, -14.0), (36.8, -13.2)], 96)
    vesti(tenuta, bpy.data.materials["gomma"])
    return [*pezzi, tenuta]


def crea(variante="nuovo"):
    q = M.quote(ID)
    s, h, rf, rc = q["spessore_flangia"], q["altezza_centraggio"], q["diametro_flangia"] / 2, q["diametro_centraggio"] / 2 - 0.05
    faccia, fondo = -q["larghezza"], -q["larghezza_coperchio"]
    vecchio, spaccato = variante in ("arrugginito", "rumoroso"), variante == "spaccato"
    corpo = materiale("tornito", (0.35, 0.22, 0.15) if vecchio else (0.62, 0.62, 0.63), 0.3 if vecchio else 1.0, 0.8 if vecchio else 0.33, normale_tornitura("n_mozzo", 0.07, 7))
    lucido = materiale("lavorato", (0.32, 0.22, 0.17) if vecchio else (0.5, 0.5, 0.51), 0.8, 0.45)
    fusione = materiale("forgiato", (0.2, 0.13, 0.09) if vecchio else (0.35, 0.35, 0.36), 0.6, 0.6)
    flangia = M.quote("disco_freno_post")["spessore_flangia"]
    piste = [(q["raggio_sfere"], z) for z in FILE] if spaccato else []
    gola = q["diametro_sfere"] / 2 + 0.05
    ri, ro = BORDI

    # Flangia che gira col disco: davanti e' cava, dietro finisce nel suo perno pieno.
    gira = tornito("gira", [(0, -57), (13, -57), (17.5, -75.4), (24, -76), (27.6, -75.4), (ri, -74.4), *[p for c in piste for p in incavo(*c, gola, ri, 1)], (ri, -25), (32, -20.5), (36, -12.5), (40, -s), (rf - 0.8, -s), (rf, -s + 0.8), (rf, -0.8), (rf - 0.8, 0),
                            (rc + 0.8, 0), (rc, -0.4), (rc, flangia + 0.5), (rc - 0.3, flangia + 1), (rc - 0.3, h - 2), (rc - 2, h), (28, h), (26, h - 2), (25, -4), (23.4, -11), (18.5, -39), (14.5, -43), (0, -44)], 128)
    ip = q["interasse_fori"] / 2
    for i in range(int(q["numero_fori_ruota"])):  # dietro ogni bullone la flangia e' piu' grossa
        rinforzo = unary_union([Point(*R.giro(ip, 72 * i)).buffer(11.5, 32), Point(*R.giro(37, 72 * i)).buffer(15, 32)]).convex_hull.difference(Point(0, 0).buffer(33.0, 96))
        fondi(gira, estruso("rinforzo", contorno(rinforzo), -14.2, -s + 1.5, 0.7))
    vesti(gira, corpo)

    def taglia(o, u, m=lucido):
        vesti(u, m)
        sottrai(o, u)

    b = M.quote("bullone_ruota")
    cresta = flangia + R.POSTI["sede_bullone"] - b["lunghezza"] + M.FASE
    for i in range(int(q["numero_fori_ruota"])):
        taglia(gira, posa(M.femmina(q["diametro_filetto_ruota"] / 2 + 0.1, q["passo_filetto_ruota"], -s - 9, 4, cresta), (*R.giro(ip, 72 * i), 0)))
    v = M.quote("vite_disco_ant")
    cresta = flangia - R.POSTI["incasso_vite_disco"] - v["lunghezza"] + M.FASE
    taglia(gira, posa(M.femmina(v["diametro_filetto"] / 2 + 0.1, v["passo_filetto"], -s - 4, 4, cresta), (*R.giro(ip, q["angolo_vite_disco"]), 0)))
    taglia(gira, posa(tornito("invito", [(0, -1.6), (3.6, -1.6), (6.0, 0.8), (0, 0.8)], 48), (*R.giro(ip, q["angolo_vite_disco"]), 0)))  # la punta del cono passa la flangia sottile del disco

    # Anello fermo, con quattro orecchie: la loro faccia dietro appoggia sull'asse.
    re, rv = q["diametro_corpo"] / 2, q["raggio_viti"]
    fermo = tornito("fermo", [(38, -79), (re - 1.5, -79), (re - 0.3, -77.8), (re - 0.3, faccia + 5), (41.5, faccia + 14), (41.5, -17.5), (40, -16), (35.6, -16), (ro, -17.5),
                              *[p for c in reversed(piste) for p in incavo(*c, gola, ro, -1)], (ro, -70), (38, -72)], 128)
    angoli = R.angoli_viti_mozzo()
    piastra = unary_union([Point(0, 0).buffer(48, 64), *[Point(*R.giro(rv, g)).buffer(11.6, 32).union(Point(*R.giro(38, g)).buffer(17, 32)).convex_hull for g in angoli]])
    piastra = estruso("piastra", contorno(piastra.buffer(5, 16).buffer(-5, 16)), faccia, faccia + 12, 0.8)
    sottrai(piastra, cilindro((0, 0, faccia - 5), (0, 0, faccia + 20), 40, 96, 0.1))
    fondi(fermo, piastra)
    vesti(fermo, fusione)
    w = M.quote("vite_mozzo_post")
    cresta = R.POSTI["vite_mozzo_z"] - R.POSTI["mozzo"] + w["lunghezza"] - M.FASE
    for g in angoli:
        taglia(fermo, posa(M.femmina(w["diametro_filetto"] / 2 + 0.1, w["passo_filetto"], faccia - 4, faccia + 15, cresta), (*R.giro(rv, g), 0)))

    # Coperchio nero: un tappo piantato nell'anello fermo, con la torretta del sensore e l'inserto della sua vite.
    cima = h - q["altezza_totale"]
    rs, rx = q["raggio_sensore"], q["raggio_sensore"] - q["distanza_vite_sensore"]
    g = R.POSTI["sensore_angolo"]
    sensore, vite = R.giro(rs, g), R.giro(rx, g)
    coperchio = tornito("coperchio", [(0, fondo + 0.7), (36.2, fondo + 0.7), (37, fondo), (40.2, fondo), (41, fondo + 0.8), (41, -79.05), (37.95, -79.05), (37.95, -73.5), (36.9, -73.5), (36.9, fondo + 2.7), (0, fondo + 2.7)], 128)
    torre = unary_union([Point(*sensore).buffer(8.4, 48), Point(*vite).buffer(6.6, 32), unary_union([Point(*sensore).buffer(5, 32), Point(*vite).buffer(5, 32)]).convex_hull]).buffer(2, 16).buffer(-2, 16)
    fondi(coperchio, estruso("torre", contorno(torre), cima, fondo + 2.0, 0.5))
    sottrai(coperchio, cilindro((*sensore, cima - 5), (*sensore, -78.2), q["diametro_foro_sensore"] / 2, 64, 0.1))
    sottrai(coperchio, cilindro((*vite, cima - 5), (*vite, cima + 13), 4.5, 48, 0.1))
    vesti(coperchio, materiale("plastica", (0.025, 0.025, 0.027), 0.0, 0.5))
    y = M.quote("vite_sensore_ant")
    inserto = cilindro((*vite, cima + 0.02), (*vite, cima + 12.98), 4.48, 48, 0.2)
    cresta = cima - M.quote("sensore_giri_post")["spessore_flangia"] + y["lunghezza"] - M.FASE
    sottrai(inserto, posa(M.femmina(y["diametro_filetto"] / 2 + 0.1, y["passo_filetto"], cima - 3, cima + 11.9, cresta), (*vite, 0)))
    vesti(inserto, materiale("zinco", *(M.ZINCO if not vecchio else ((0.45, 0.36, 0.26), 0.6, 0.6))))

    # Anello magnetico del sensore giri, in fondo al perno.
    a0, a1, za = ANELLO
    anello = tornito("anello", [(a0, za), (a1 - 0.4, za), (a1, za + 0.4), (a1, za + 1.6), (a0 + 1.2, za + 1.6), (a0 + 1.2, za + 5.5), (a0, za + 5.5)], 96)
    vesti(anello, materiale("gomma", (0.02, 0.02, 0.02), 0.0, 0.5))
    pezzi = [gira, fermo, coperchio, inserto, anello]
    if variante == "rumoroso":  # grasso e ruggine spinti fuori dalla tenuta
        orlo = [R.giro(43.6 + 0.8 * math.sin(math.radians(3 * k + 20)) + 0.6 * math.sin(math.radians(7 * k)) + 0.3 * math.sin(math.radians(17 * k)), k) for k in range(0, 360, 3)]
        cola = estruso("cola", orlo, -23.5, -17.8, 0.9)
        sottrai(cola, cilindro((0, 0, -40), (0, 0, 0), 41.6, 96, 0.1))
        vesti(cola, materiale("colatura", (0.20, 0.08, 0.03), 0.0, 0.3))
        pezzi.append(cola)
    if spaccato:
        pezzi += dentro(q)
        rosso = materiale("taglio", (0.55, 0.03, 0.02), 0.0, 0.5)
        for o in pezzi:
            if o.name.startswith("sfera"):
                continue
            g0, g1 = (228, 276) if o is gira else (222, 306)
            u = estruso("spicchio", [(0, 0), *[R.giro(140, k) for k in np.linspace(g0, g1, 9)]], -120, 60)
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
