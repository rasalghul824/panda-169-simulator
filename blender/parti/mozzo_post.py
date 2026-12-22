"""Mozzo posteriore con cuscinetto integrato: la flangia gira, l'anello interno resta sul fuso.

Origine: asse ruota, faccia del mozzo su cui appoggia il tamburo. +Z = ruota, -X = alto, +Y = avanti.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, maschio, materiale, normale_tornitura, posa, rifinisci, ruggine, sottrai, tornito, unisci, uv_cubica, vesti  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "mozzo_post"
SEDE_DADO = -6.0  # fine dell'anello interno: qui stringe il dado


def crea(variante="nuovo"):
    q = quote(ID)
    h, s, rf, rb = q["altezza_centraggio"], q["spessore_flangia"], q["diametro_flangia"] / 2, q["diametro_corpo"] / 2
    fondo = h - q["altezza_totale"]
    rd, rr, rc, ri = q["diametro_centraggio_tamburo"] / 2 - 0.05, q["diametro_centraggio_ruota"] / 2 - 0.05, q["diametro_sede_coperchietto"] / 2, q["diametro_interno"] / 2
    corpo = tornito("corpo", [(25.5, fondo + 1), (rb - 1, fondo + 1), (rb, fondo + 2), (rb, -s - 3), (rb + 3, -s), (rf - 0.8, -s), (rf, -s + 0.8), (rf, -0.8), (rf - 0.8, 0), (rd + 0.8, 0), (rd, -0.5), (rd, 6.2),
                              (rr, 6.9), (rr, h - 1.5), (rr - 1, h), (rc + 0.6, h), (rc, h - 0.8), (rc, 3), (25.5, 2.5)], 128)
    anello = tornito("anello", [(ri + 0.8, fondo), (21.5, fondo), (22, fondo + 0.5), (22, SEDE_DADO - 0.5), (21.5, SEDE_DADO), (ri + 0.8, SEDE_DADO), (ri, SEDE_DADO - 0.8), (ri, fondo + 0.8)], 96)
    tenuta = tornito("tenuta", [(22.05, SEDE_DADO - 4), (25.45, SEDE_DADO - 4), (25.45, SEDE_DADO - 1), (22.05, SEDE_DADO - 1.4)], 96)
    magnete = tornito("magnete", [(22.05, fondo + 1.2), (25.45, fondo + 1.2), (25.45, fondo + 4), (22.05, fondo + 4)], 96)
    vecchio = variante == "rumoroso"
    if vecchio:
        uv_cubica(corpo, 25)
        acciaio = materiale("acciaio", (0.35, 0.22, 0.15), 0.3, 0.85, immagine=ruggine("t_mozzo_post", (0.44, 0.42, 0.40), (0.34, 0.18, 0.11), 0.6, 451))
    else:
        acciaio = materiale("acciaio", (0.62, 0.62, 0.63), 1.0, 0.33, normale_tornitura("n_mozzo_post", 0.07, 45))
    vesti(corpo, acciaio)
    ip = q["interasse_fori"] / 2
    for a, d, p in [(90 * i, q["diametro_filetto_ruota"], q["passo_filetto_ruota"]) for i in range(4)] + [(45, q["diametro_filetto_viti"], 1.25), (225, q["diametro_filetto_viti"], 1.25)]:
        # Stesse fasi del mozzo anteriore: bulloni ruota e viti da 12 sono gli stessi pezzi.
        u = maschio(d / 2 - (0.52 * p if d > 10 else 0.65), p, -13.3 if d > 10 else -13.175, 4)
        vesti(u, acciaio)
        sottrai(corpo, posa(u, (ip * math.cos(math.radians(a)), ip * math.sin(math.radians(a)), 0)))
    pezzi = [(corpo, None), (anello, materiale("anello", (0.66, 0.66, 0.68), 1.0, 0.2)), (tenuta, materiale("gomma", (0.02, 0.02, 0.022), 0, 0.5)), (magnete, materiale("magnete", (0.10, 0.045, 0.03), 0.1, 0.6))]
    for o, m in pezzi:
        if m:
            vesti(o, m)
        chiudi(o)
    ogg = unisci([o for o, _ in pezzi], ID)
    rifinisci(ogg, 35)
    return ogg

if __name__ == "__main__":
    genera(ID, crea)
