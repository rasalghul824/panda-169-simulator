"""Supporto superiore in gomma con bussola in acciaio. Asse Z = stelo, z=0 = spallamento dello stelo."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import (carica, chiudi, crepe, esporta, fondi, materiale, posa, rifinisci, scena_vuota, tornito,  # noqa: E402
                    unisci, vesti)

ID = "supporto_ammortizzatore_ant"
BASE, SOTTO = 11.0, 2.9  # la bussola poggia sull'anello interno del cuscinetto; la gomma sfiora il piattello


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    r, z1, rf, rb, rc = q["diametro"] / 2, SOTTO + q["altezza"], q["diametro_foro"] / 2, q["diametro_bussola"] / 2, q["diametro_cavita"] / 2
    zb = BASE + q["spessore_bussola"]
    bussola = tornito("bussola", [(rf, BASE), (19.5, BASE), (rb, BASE + 2), (rb, zb), (rf, zb)], 96)
    gomma = tornito("gomma", [(rb + 0.03, BASE + 2.2), (rb + 0.7, BASE - 1.5), (rb + 1.5, SOTTO + 1.5), (33, SOTTO), (r - 2, SOTTO), (r, SOTTO + 2), (r, 12), (r - 3, 14.5), (r - 3, 19),
                              (r, 21.5), (r, 29), (r - 3.5, 32), (r - 4, z1 - 2), (r - 6, z1), (rc + 2, z1), (rc, z1 - 2), (rc - 0.5, zb + 1.5), (rb + 2, zb), (rb + 0.03, zb - 0.4)], 128)
    for a in (0, 1, 2):  # dentini di riferimento, come in foto
        fondi(gomma, posa(tornito("dente", [(0, 5), (4.5, 5), (4.5, 10.5), (0, 10.5)], 24), (r * [1, -0.5, -0.5][a] * 0.985, r * [0, 0.866, -0.866][a] * 0.985, 0)))
    if variante == "nuovo":
        vesti(gomma, materiale("gomma", (0.022, 0.022, 0.024), 0, 0.6))
    else:
        col, nor = crepe("t_supporto_sup", 161, quante=110)
        for d in gomma.data.uv_layers.active.data:
            d.uv[0], d.uv[1] = d.uv[0] * 3, d.uv[1] / 6
        vesti(gomma, materiale("gomma", (0.1, 0.1, 0.09), 0, 0.9, nor, col))
    vesti(bussola, materiale("acciaio", (0.55, 0.54, 0.52) if variante == "nuovo" else (0.28, 0.17, 0.10), 1.0 if variante == "nuovo" else 0.4, 0.4 if variante == "nuovo" else 0.85))
    for o in (gomma, bussola):
        chiudi(o)
    ogg = unisci([gomma, bussola], ID)
    rifinisci(ogg, 35)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
