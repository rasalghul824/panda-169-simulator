"""Ammortizzatore posteriore, tutto esteso. Asse Z, z=0 = centro dell'occhio inferiore; i fori sono lungo Y.

Ogni parte ha un materiale suo: il gioco fa rientrare quelle alte (parapolvere, cromo, gomma_alta, canotto_alto).
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, cilindro, fondi, materiale, posa, rifinisci, ruggine, sottrai, tornito, unisci, uv_cubica, vesti  # noqa: E402
from minuteria import genera, quote  # noqa: E402
from mathutils import Euler  # noqa: E402

ID = "ammortizzatore_post"


def crea(variante="nuovo"):
    q = quote(ID)
    n, r, rs, rp, ro, lo = q["lunghezza_estesa"], q["diametro_corpo"] / 2, q["diametro_stelo"] / 2, q["diametro_parapolvere"] / 2, q["diametro_occhio"] / 2, q["larghezza_occhio"] / 2
    cima = q["lunghezza_compressa"] - 29  # tutto rientrato, il corpo non tocca il fondo del parapolvere
    corpo = tornito("corpo", [(0, ro - 3), (8, ro - 3), (12, ro + 3), (r - 2, ro + 7), (r, ro + 10), (r, cima - 2), (r - 2, cima), (rs + 0.15, cima), (rs + 0.15, ro + 14), (0, ro + 14)], 96)
    alto = tornito("parapolvere", [(0, n - ro + 3), (7, n - ro + 3), (9, n - ro - 3), (rp - 2, n - ro - 5), (rp, n - ro - 8), (rp, n - ro - q["lunghezza_parapolvere"]), (rp - 1.5, n - ro - q["lunghezza_parapolvere"]),
                                   (rp - 1.5, n - ro - 8.5), (rs + 0.02, n - ro - 7), (0, n - ro - 7)], 96)
    stelo = tornito("stelo", [(0, cima - 60), (rs - 0.5, cima - 60), (rs, cima - 59.5), (rs, n - ro - 7.03), (0, n - ro - 7.03)], 48)
    pezzi = []
    bagnato = variante == "trasudante"
    nero = materiale("vernice", (0.016, 0.016, 0.018), 0.0, 0.3)
    if bagnato:
        uv_cubica(corpo, 50)
        nero = materiale("vernice", (0.1, 0.09, 0.08), 0.0, 0.2, immagine=ruggine("t_ammo_post", (0.10, 0.09, 0.08), (0.02, 0.016, 0.01), 0.6, 531))
    for ogg, z, foro, canna, nome, mat in ((corpo, 0, q["diametro_foro_basso"], q["lunghezza_canotto_basso"], "basso", nero),
                                           (alto, n, q["diametro_foro_alto"], q["lunghezza_canotto_alto"], "alto", materiale("parapolvere", (0.016, 0.016, 0.018) if not bagnato else (0.09, 0.08, 0.07), 0.0, 0.32 if not bagnato else 0.75))):
        fondi(ogg, cilindro((0, -lo, z), (0, lo, z), ro, 72, 1))
        sottrai(ogg, cilindro((0, -40, z), (0, 40, z), ro - 3, 72, 0.1))
        vesti(ogg, mat)
        pezzi.append(ogg)
        rc = foro / 2 + 3
        canna -= 0.1  # un velo d'aria tra le due facce
        gomma = tornito("gomma", [(rc + 0.03, -lo - 1.5), (ro - 5, -lo - 1.5), (ro - 3.03, -lo + 0.5), (ro - 3.03, lo - 0.5), (ro - 5, lo + 1.5), (rc + 0.03, lo + 1.5)], 64)
        canotto = tornito("canotto", [(foro / 2, -canna / 2), (rc, -canna / 2), (rc, canna / 2), (foro / 2, canna / 2)], 48)
        for o, m in ((gomma, materiale("gomma_" + nome, (0.025, 0.025, 0.027), 0, 0.65)), (canotto, materiale("canotto_" + nome, (0.6, 0.6, 0.61), 1.0, 0.35))):
            pezzi.append(posa(o, (0, 0, z), Euler((math.radians(90), 0, 0))))
            vesti(o, m)
    vesti(stelo, materiale("cromo", (0.78, 0.78, 0.80), 1.0, 0.08))
    pezzi.append(stelo)
    for o in pezzi:
        chiudi(o)
    ogg = unisci(pezzi, ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    genera(ID, crea)
