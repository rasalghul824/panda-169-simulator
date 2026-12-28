"""Mozzo posteriore con cuscinetto, per il ponte torcente. Non porta il moto: dietro e' chiuso da un coperchio, dove entra il sensore giri.

z=0 = faccia su cui appoggia il disco, +Z = lato ruota.
"""
import sys
from pathlib import Path

from shapely.geometry import Point
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import freno_post as R  # noqa: E402
import minuteria as M  # noqa: E402
from comune import chiudi, cilindro, estruso, fondi, materiale, normale_tornitura, posa, rifinisci, sottrai, tornito, unisci, vesti  # noqa: E402

ID = "mozzo_post"


def crea(variante="nuovo"):
    q = M.quote(ID)
    s, h, rf, rc = q["spessore_flangia"], q["altezza_centraggio"], q["diametro_flangia"] / 2, q["diametro_centraggio"] / 2 - 0.05
    fondo = h - q["larghezza"]
    faccia = M.quote("attacco_post")["faccia_mozzo"] + M.quote("parapolvere_post")["spessore"] - R.POSTI["mozzo"]  # appoggia sul parapolvere
    vecchio = variante == "arrugginito"
    corpo = materiale("tornito", (0.35, 0.22, 0.15) if vecchio else (0.62, 0.62, 0.63), 0.3 if vecchio else 1.0, 0.8 if vecchio else 0.33, normale_tornitura("n_mozzo", 0.07, 7))
    lucido = materiale("lavorato", (0.32, 0.22, 0.17) if vecchio else (0.5, 0.5, 0.51), 0.8, 0.45)
    fusione = materiale("forgiato", (0.2, 0.13, 0.09) if vecchio else (0.35, 0.35, 0.36), 0.6, 0.6)
    flangia = M.quote("disco_freno_post")["spessore_flangia"]

    # Flangia che gira col disco: davanti e' cava, dietro finisce nel suo perno.
    gira = tornito("gira", [(0, fondo + 3), (26, fondo + 3), (26, -s - 22), (30, -s - 16), (36, -s - 9), (38, -s), (rf - 0.8, -s), (rf, -s + 0.8), (rf, -0.8), (rf - 0.8, 0),
                            (rc + 0.8, 0), (rc, -0.4), (rc, flangia + 0.5), (rc - 0.3, flangia + 1), (rc - 0.3, h - 2), (rc - 2, h), (28, h), (26, h - 2), (25, -10), (20, -17), (0, -18)], 128)
    vesti(gira, corpo)

    def taglia(o, u, m=lucido):
        vesti(u, m)
        sottrai(o, u)

    ip = q["interasse_fori"] / 2
    b = M.quote("bullone_ruota")
    cresta = flangia + R.POSTI["sede_bullone"] - b["lunghezza"] + M.FASE
    for i in range(int(q["numero_fori_ruota"])):
        taglia(gira, posa(M.femmina(q["diametro_filetto_ruota"] / 2 + 0.1, q["passo_filetto_ruota"], -s - 4, 4, cresta), (*R.giro(ip, 72 * i), 0)))
    v = M.quote("vite_disco_ant")
    cresta = flangia - R.POSTI["incasso_vite_disco"] - v["lunghezza"] + M.FASE
    taglia(gira, posa(M.femmina(v["diametro_filetto"] / 2 + 0.1, v["passo_filetto"], -s - 4, 4, cresta), (*R.giro(ip, q["angolo_vite_disco"]), 0)))
    taglia(gira, posa(tornito("invito", [(0, -1.6), (3.6, -1.6), (6.0, 0.8), (0, 0.8)], 48), (*R.giro(ip, q["angolo_vite_disco"]), 0)))  # la punta del cono passa la flangia sottile del disco

    # Anello fermo, con quattro orecchie.
    re, rv = q["diametro_corpo"] / 2, q["raggio_viti"]
    fermo = tornito("fermo", [(32.5, fondo), (re - 1.5, fondo), (re - 0.3, fondo + 1.2), (re - 0.3, faccia + 6), (44, faccia + 8), (44, -s - 3), (41, -s - 3), (39, -s - 10), (32.5, -s - 17)], 96)
    angoli = R.angoli_viti_mozzo()
    piastra = unary_union([Point(0, 0).buffer(50, 64), *[Point(*R.giro(rv, g)).buffer(11.6, 32).union(Point(*R.giro(38, g)).buffer(17, 32)).convex_hull for g in angoli]])
    piastra = estruso("piastra", list(piastra.buffer(4, 16).buffer(-4, 16).exterior.coords)[:-1], faccia, faccia + 12, 0.8)
    sottrai(piastra, cilindro((0, 0, faccia - 5), (0, 0, faccia + 20), 42, 96, 0.1))
    fondi(fermo, piastra)
    vesti(fermo, fusione)
    w = M.quote("vite_mozzo_ant")
    cresta = R.POSTI["vite_mozzo_z"] - R.POSTI["mozzo"] + w["lunghezza"] - M.FASE
    for g in angoli:
        taglia(fermo, posa(M.femmina(w["diametro_filetto"] / 2 + 0.1, w["passo_filetto"], faccia - 4, faccia + 15, cresta), (*R.giro(rv, g), 0)))
    # Coperchio nero, con la torretta del sensore giri (arriva al passo 3b).
    coperchio = tornito("coperchio", [(0, fondo - 5), (33, fondo - 5), (36, fondo - 3.5), (36, fondo - 0.1), (0, fondo - 0.1)], 96)
    fondi(coperchio, cilindro((22, 0, fondo - 14), (22, 0, fondo - 2), 9.5, 48, 1.0))
    fondi(coperchio, cilindro((22, -16, fondo - 11), (22, -16, fondo - 2), 5.5, 32, 0.8))
    fondi(coperchio, estruso("costa", [(16, -16), (28, -16), (28, 0), (16, 0)], fondo - 10, fondo - 3, 0.5))
    sottrai(coperchio, cilindro((22, 0, fondo - 17), (22, 0, fondo - 4), 6.3, 48, 0.1))
    vesti(coperchio, materiale("plastica", (0.025, 0.025, 0.027), 0.0, 0.5))
    pezzi = [gira, fermo, coperchio]
    for o in pezzi:
        chiudi(o)
    ogg = unisci(pezzi, ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
