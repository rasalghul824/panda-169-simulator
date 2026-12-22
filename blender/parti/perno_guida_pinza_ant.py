"""Perno su cui scorre e ruota la pinza. z=0 = punta filettata, la testa e' a -Z."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comune import carica, esporta, materiale, rifinisci, ruggine, scena_vuota, sottrai, tornito, uv_cubica, vesti  # noqa: E402

ID = "perno_guida_pinza_ant"


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    n, rg, rt, rf, p = q["lunghezza"], q["diametro_gambo"] / 2, q["diametro_testa"] / 2, q["diametro_filetto"] / 2, q["passo_filetto"]
    profilo = [(0, 0), (rf - 1.2, 0)]
    giri = int((q["lunghezza_filetto"] - 1) / p)
    for i in range(giri):  # filetto a gole chiuse
        profilo += [(rf, -1 - (i + 0.5) * p), (rf - 0.61 * p, -1 - (i + 1) * p)]
    profilo += [(rg, -q["lunghezza_filetto"] - 0.8), (rg, -n + 8), (rt - 0.6, -n + 8), (rt, -n + 7.4), (rt, -n + 0.8), (rt - 0.8, -n), (0, -n)]
    ogg = tornito(ID, profilo, 48)
    r = q["chiave_esagonale"] / math.sqrt(3)
    sottrai(ogg, tornito("chiave", [(0, -n - 2), (r, -n - 2), (r, -n + 5), (0, -n + 6.5)], 6))
    if variante == "nuovo":
        vesti(ogg, materiale("zinco", (0.74, 0.73, 0.68), 1.0, 0.28))
    else:
        uv_cubica(ogg, 25)
        vesti(ogg, materiale("zinco", (0.4, 0.3, 0.2), 0.3, 0.75,
                             immagine=ruggine("t_grippato", (0.45, 0.42, 0.38), (0.36, 0.18, 0.09), 0.75, 12)))
    rifinisci(ogg)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
