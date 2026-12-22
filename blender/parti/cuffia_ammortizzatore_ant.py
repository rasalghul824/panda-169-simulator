"""Cuffia parapolvere a soffietto. z=0 = spallamento dello stelo; il labbro alto entra nella gola del tampone."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import carica, chiudi, crepe, esporta, estruso, materiale, posa, rifinisci, scena_vuota, sottrai, tornito, vesti  # noqa: E402

ID = "cuffia_ammortizzatore_ant"
LABBRO = -72.8  # sotto il bordo alto della gola del tampone


def crea(variante="nuova"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    s, n = q["spessore"], int(q["pieghe"])
    ra, rb, re = q["diametro_interno_alto"] / 2, q["diametro_interno_basso"] / 2, q["diametro_esterno"] / 2
    fondo = LABBRO - q["lunghezza"]
    z0, z1 = LABBRO - 13, fondo + 14
    p = (z0 - z1) / n
    # Superficie interna dall'alto in basso, poi la stessa verso fuori: le pieghe arrivano al diametro esterno.
    dentro = [(ra, LABBRO), (ra, LABBRO - 3.6), (ra + 5.5, LABBRO - 4.6), (re - s - 4, z0 + 3)]
    for i in range(n):
        dentro += [(re - s - 4.5, z0 - i * p), (re - s * 1.3, z0 - (i + 0.5) * p)]
    dentro += [(re - s - 4.5, z1), (rb, z1 - 4), (rb, fondo)]
    fuori = [(ra + s + 1, LABBRO), (ra + s + 1, LABBRO - 1.6), (ra + s + 6, LABBRO - 2.8), (re - 3.2, z0 + 3 + s)]
    for i in range(n):
        fuori += [(re - 3.0, z0 - i * p), (re, z0 - (i + 0.5) * p)]
    fuori += [(re - 3.0, z1), (rb + s, z1 - 3.4), (rb + s, fondo)]
    ogg = tornito(ID, dentro + fuori[::-1], 96)
    if variante == "strappata":
        zs = z0 - 6.3 * p
        strappo = [(-17, 1), (-9, 5.5), (0, 3), (8, 6.5), (18, 0), (10, -4.5), (1, -8), (-8, -4)]
        from mathutils import Euler
        sottrai(ogg, posa(estruso("strappo", [(x, y * 2.2) for x, y in strappo], 5, 60), (0, 0, zs), Euler((math.radians(90), 0, math.radians(75)))))
    if variante == "nuova":
        vesti(ogg, materiale("gomma", (0.025, 0.025, 0.027), 0, 0.55))
    else:
        col, nor = crepe("t_cuffia", 201, quante=80)
        for d in ogg.data.uv_layers.active.data:
            d.uv[0], d.uv[1] = d.uv[0] * 2, d.uv[1] / 8
        vesti(ogg, materiale("gomma", (0.1, 0.1, 0.09), 0, 0.9, nor, col))
    chiudi(ogg)
    rifinisci(ogg, 40)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
