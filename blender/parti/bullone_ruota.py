"""Bullone ruota M12x1,25 conico. z=0 = inizio del cono, filetto a -Z, testa a +Z (lato esterno)."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import carica, chiudi, esporta, fondi, materiale, rifinisci, ruggine, scena_vuota, tornito, uv_cubica, vesti  # noqa: E402
from tubo_freno_ant import esagono  # noqa: E402

ID = "bullone_ruota"
FASE = 0.655  # dalla punta alla prima cresta: mette il filetto in fase con i fori del mozzo


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    r, p, n = q["diametro_filetto"] / 2, q["passo_filetto"], q["lunghezza_filetto"]
    rc = q["diametro_cono"] / 2
    hc = (rc - r) / math.tan(math.radians(q["angolo_cono"] / 2))
    testa = q["lunghezza_totale"] - n
    profilo, z = [(0, -n), (r - 1.1, -n)], -n + FASE
    while z < -2.2:
        profilo += [(r - 0.1, z), (r - 0.62 * p, z + p / 2)]
        z += p
    profilo += [(r - 0.62 * p, -1.0), (r - 0.05, -0.4), (r - 0.05, 0), (rc, hc), (rc + 0.6, hc + 0.4), (rc + 0.6, hc + 1.8), (rc - 1.2, hc + 2.2), (rc - 1.2, testa - 1), (0, testa - 1)]
    ogg = tornito(ID, profilo, 48)
    fondi(ogg, esagono(q["chiave"], hc + 1.5, testa))
    if variante == "nuovo":
        vesti(ogg, materiale("zinco", (0.70, 0.70, 0.69), 1.0, 0.3))
    else:
        uv_cubica(ogg, 25)
        vesti(ogg, materiale("zinco", (0.4, 0.3, 0.2), 0.3, 0.85, immagine=ruggine("t_bullone", (0.42, 0.38, 0.34), (0.35, 0.18, 0.10), 0.7, 91)))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
