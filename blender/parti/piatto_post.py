"""Piatto portaganasce con appoggio basso e i quattro bulloni che lo tengono all'assale.

Origine: asse ruota, faccia del mozzo su cui appoggia il tamburo. +Z = ruota, -X = alto, +Y = avanti.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, cilindro, estruso, fondi, materiale, posa, rifinisci, ruggine, sottrai, tornito, unisci, uv_cubica, vesti  # noqa: E402
from minuteria import ZINCO, esagono, genera, quote, tubo3d  # noqa: E402
import bpy  # noqa: E402
from cavo_freno_mano_post import linea  # noqa: E402

ID = "piatto_post"
FACCIA = -49.0
CENTRO_GANASCIA = 84.2


def crea(variante="nuovo"):
    q = quote(ID)
    s, r, rf, m = q["spessore"], q["diametro"] / 2, q["diametro_foro_centrale"] / 2, q["mezza_larghezza_appoggio"]
    z0 = FACCIA - s
    ogg = tornito(ID, [(rf, z0), (r - 5, z0), (r - 3, z0 - 5), (r, z0 - 5), (r - 1.5, FACCIA - 1), (r - 3, FACCIA), (rf, FACCIA)], 128)
    for lato in (0, 180):
        for a in (-38, 0, 38):
            t = math.radians(lato + a)
            x, y = -CENTRO_GANASCIA * math.sin(t), CENTRO_GANASCIA * math.cos(t)
            fondi(ogg, posa(tornito("bozza", [(0, z0 + 1), (6.5, z0 + 1), (6.5, FACCIA), (4, -44.05), (0, -44.05)], 32), (x, y, 0)))
    fondi(ogg, estruso("appoggio", [(57.5, -m), (76, -m), (76, m), (57.5, m)], z0 + 1, -23, 0.6))
    fondi(ogg, estruso("rinforzo", [(56, -m - 8), (79, -m - 8), (79, m + 8), (56, m + 8)], z0 + 1, -45.5, 1))
    fori = [(-60.0, 0, 7.8), (-77.0, 0, 7.8), (-66.0, -17.5, 3.3), (-66.0, 17.5, 3.3), (0, 72, 2.4), (0, -72, 2.4)]
    for x, y, d in fori:
        sottrai(ogg, cilindro((x, y, z0 - 5), (x, y, FACCIA + 4.4), d, 40, 0.1))
    sottrai(ogg, tubo3d("passaggio", linea()[-10:], 5.0, 24))
    if variante == "nuovo":
        lam = materiale("vernice", (0.03, 0.03, 0.032), 0.1, 0.45)
    else:
        uv_cubica(ogg, 50)
        lam = materiale("vernice", (0.2, 0.12, 0.08), 0.2, 0.9, immagine=ruggine("t_piatto", (0.07, 0.065, 0.06), (0.33, 0.17, 0.10), 0.6, 441))
    vesti(ogg, lam)
    chiudi(ogg)
    pezzi, a = [ogg], q["interasse_dadi"] / 2 / math.sqrt(2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            pezzi.append(vesti_dado(posa(esagono(11, FACCIA + 0.03, FACCIA + 5), (sx * a, sy * a, 0))))
    tutto = unisci(pezzi, ID)
    rifinisci(tutto, 30)
    return tutto


def vesti_dado(o):
    m = bpy.data.materials.get("zinco") or materiale("zinco", *ZINCO)
    vesti(o, m)
    return o

if __name__ == "__main__":
    genera(ID, crea)
