"""Mozzo della ruota anteriore motrice. z=0 = faccia su cui appoggia il disco, +Z = lato ruota."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comune import (carica, chiudi, esporta, estruso, maschio, materiale, normale_tornitura, posa, rifinisci,  # noqa: E402
                    ruggine, scena_vuota, sottrai, tornito, uv_cubica, vesti)

ID = "mozzo_ant"


def scanalato(q):
    """Profilo a denti: pieno dove passa l'albero."""
    n, re, ri = int(q["denti"]), q["diametro_scanalato_max"] / 2, q["diametro_scanalato_min"] / 2
    passo, p = 2 * math.pi / n, []
    for i in range(n):
        for f, r in ((-0.34, ri), (-0.17, re), (0.17, re), (0.34, ri)):
            a = (i + f) * passo
            p.append((r * math.cos(a), r * math.sin(a)))
    return p


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    s, h = q["spessore_flangia"], q["altezza_centraggio"]
    fondo = h - q["altezza_totale"]
    rf, rd, rr = q["diametro_flangia"] / 2, q["diametro_centraggio_disco"] / 2 - 0.05, q["diametro_centraggio_ruota"] / 2 - 0.05
    rs, rg, rt, rc = q["diametro_spallamento"] / 2, q["diametro_gradino"] / 2, q["diametro_sede_cuscinetto"] / 2, q["diametro_cavita_dado"] / 2
    ri = q["diametro_scanalato_min"] / 2 - 1
    profilo = [(ri, fondo), (rt - 1.5, fondo), (rt, fondo + 1.5), (rt, -s - 5.4), (rt - 0.4, -s - 5.2), (rt - 0.4, -s - 5), (rs - 0.5, -s - 5), (rs, -s - 4.5),
               (rs, -s - 2.5), (rg - 0.5, -s - 2.5), (rg, -s - 2), (rg, -s), (rf - 0.8, -s), (rf, -s + 0.8), (rf, -0.8), (rf - 0.8, 0),
               (rd + 0.8, 0), (rd, -0.5), (rd, 6.2), (rr, 6.9), (rr, h - 1.5), (rr - 1.5, h), (rc + 1, h), (rc, h - 1), (rc, -4), (rc - 3, -7), (ri, -7)]
    ogg = tornito(ID, profilo, 128)
    vecchio = variante == "arrugginito"
    if vecchio:
        uv_cubica(ogg, 25)
        corpo = materiale("tornito", (0.35, 0.22, 0.15), 0.3, 0.85, immagine=ruggine("t_mozzo", (0.44, 0.42, 0.40), (0.34, 0.18, 0.11), 0.6, 61))
        lucido = materiale("lavorato", (0.32, 0.22, 0.17), 0.7, 0.6)
    else:
        corpo = materiale("tornito", (0.62, 0.62, 0.63), 1.0, 0.33, normale_tornitura("n_mozzo", 0.07, 7))
        lucido = materiale("lavorato", (0.50, 0.50, 0.51), 1.0, 0.38)
    vesti(ogg, corpo)

    def taglia(u):
        vesti(u, lucido)
        sottrai(ogg, u)

    taglia(estruso("scanalato", scanalato(q), fondo - 5, 5))
    taglia(tornito("invito", [(0, fondo - 3), (q["diametro_scanalato_max"] / 2 + 4.6, fondo - 3), (q["diametro_scanalato_min"] / 2, fondo + 3.2), (0, fondo + 3.2)], 96))
    ip = q["interasse_fori"] / 2
    for i in range(4):
        a = math.radians(90 * i)
        taglia(posa(maschio(q["diametro_filetto_ruota"] / 2 - 0.52 * q["passo_filetto_ruota"], q["passo_filetto_ruota"], -13.3, 4), (ip * math.cos(a), ip * math.sin(a), 0)))
    for g in (45, 225):
        a = math.radians(g)
        taglia(posa(maschio(q["diametro_filetto_disco"] / 2 - 0.65, 1.25, -13.175, 4), (ip * math.cos(a), ip * math.sin(a), 0)))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
