"""Bullone tra ammortizzatore e montante. z=0 = sotto la testa, il gambo va verso -Z."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import (carica, chiudi, esporta, fondi, materiale, rifinisci, ruggine, scena_vuota, tornito,  # noqa: E402
                    uv_cubica, vesti)
from tubo_freno_ant import esagono  # noqa: E402

ID = "bullone_montante_ant"
LISCIO = 32.0  # gambo senza filetto, dentro la staffa e il montante
FASE = 0.825  # prima cresta sopra la punta: il dado conta su questa


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    r, p, n, h, rf = q["diametro_filetto"] / 2, q["passo_filetto"], q["lunghezza"], q["altezza_testa"], q["diametro_flangia"] / 2
    profilo, z = [(0, -n), (r - 1.1, -n)], -n + FASE
    while z < -LISCIO - p:
        profilo += [(r - 0.1, z), (r - 0.62 * p, z + p / 2)]
        z += p
    profilo += [(r - 0.05, z + 0.4), (r - 0.05, 0), (rf - 0.4, 0), (rf, 0.4), (rf, 1.4), (0.8 * rf, 2.2), (0, 2.2)]
    ogg = tornito(ID, profilo, 48)
    fondi(ogg, esagono(q["chiave"], 1.2, h))
    if variante == "nuovo":
        vesti(ogg, materiale("zinco", (0.70, 0.70, 0.69), 1.0, 0.3))
    else:
        uv_cubica(ogg, 25)
        vesti(ogg, materiale("zinco", (0.4, 0.3, 0.2), 0.3, 0.85, immagine=ruggine("t_bullone_montante", (0.42, 0.38, 0.34), (0.35, 0.18, 0.10), 0.7, 131)))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
