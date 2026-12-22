"""Cuscinetto superiore: lascia ruotare molla e stelo quando si sterza. z=0 = spallamento dello stelo."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import arco, carica, chiudi, esporta, materiale, posa, rifinisci, ruggine, scena_vuota, tornito, unisci, uv_cubica, vesti  # noqa: E402

ID = "cuscinetto_ammortizzatore_ant"
CENTRO, FONDO = 4.0, -1.5  # piano delle sfere; l'anello esterno scende nel piattello


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    ri, re, rn, rm, rb = q["diametro_interno"] / 2, q["diametro_esterno"] / 2, q["diametro_collo"] / 2, q["raggio_medio_sfere"], q["diametro_sfere"] / 2
    gola = rb + 0.03
    interno = tornito("interno", [(ri, 0.5), (ri + 0.5, 0), (14.5, 0), *arco(rm, CENTRO, gola, 234, 126, 8), (14.5, 11), (rn, 11), (rn, q["altezza"] - 0.5), (rn - 0.5, q["altezza"]), (ri + 0.5, q["altezza"]), (ri, q["altezza"] - 0.5)], 96)
    cima = FONDO + q["altezza_anello"]
    esterno = tornito("esterno", [(18, FONDO), (re - 0.6, FONDO), (re, FONDO + 0.6), (re, cima - 0.6), (re - 0.6, cima), (18, cima), *arco(rm, CENTRO, gola, 54, -54, 8)], 96)
    sfere = []
    for i in range(int(q["sfere"])):
        a = 2 * math.pi * i / q["sfere"]
        sfere.append(posa(tornito("sfera", [(0, -rb), *arco(0, 0, rb, -75, 75, 10), (0, rb)], 24), (rm * math.cos(a), rm * math.sin(a), CENTRO)))
    if variante == "nuovo":
        acciaio = materiale("acciaio", (0.63, 0.63, 0.65), 1.0, 0.25)
    else:
        for o in (interno, esterno):
            uv_cubica(o, 25)
        acciaio = materiale("acciaio", (0.4, 0.3, 0.2), 0.4, 0.8, immagine=ruggine("t_cusc_sup", (0.42, 0.40, 0.38), (0.34, 0.17, 0.10), 0.6, 171))
    vesti(interno, acciaio)
    vesti(esterno, acciaio)
    lucide = materiale("sfere", (0.75, 0.75, 0.77) if variante == "nuovo" else (0.35, 0.22, 0.14), 1.0, 0.1 if variante == "nuovo" else 0.6)
    for o in sfere:
        vesti(o, lucide)
    for o in (interno, esterno, *sfere):
        chiudi(o)
    ogg = unisci([interno, esterno, *sfere], ID)
    rifinisci(ogg, 35)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
