"""Perno che blocca la pinza sul supporto. z=0 = punta (lato ruota), la testa e' a -Z."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comune import carica, cilindro, esporta, materiale, rifinisci, ruggine, scena_vuota, sottrai, tornito, uv_cubica, vesti  # noqa: E402

ID = "perno_inferiore_pinza_ant"


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    r, n, rt, h = q["diametro"] / 2, q["lunghezza"], q["diametro_testa"] / 2, q["altezza_testa"]
    ogg = tornito(ID, [(0, 0), (r - 0.4, 0), (r, -0.4), (r, -n + h), (rt - 0.3, -n + h), (rt, -n + h - 0.3), (rt, -n + 0.6), (rt - 0.6, -n), (0, -n)], 32)
    z = -q["distanza_foro_coppiglia"]
    sottrai(ogg, cilindro((0, -6, z), (0, 6, z), q["diametro_foro_coppiglia"] / 2, 16, 0.05))
    if variante == "nuovo":
        vesti(ogg, materiale("zinco", (0.72, 0.71, 0.67), 1.0, 0.3))
    else:
        uv_cubica(ogg, 25)
        vesti(ogg, materiale("zinco", (0.4, 0.3, 0.2), 0.3, 0.8, immagine=ruggine("t_perno", (0.42, 0.38, 0.34), (0.35, 0.18, 0.10), 0.8, 31)))
    rifinisci(ogg)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
