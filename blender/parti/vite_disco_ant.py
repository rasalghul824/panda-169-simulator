"""Vite corta del disco, opposta a quella con spina. z=0 = appoggio della testa sul disco, +Z = lato ruota."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import carica, chiudi, esporta, fondi, materiale, rifinisci, scena_vuota, tornito, vesti  # noqa: E402
from tubo_freno_ant import esagono  # noqa: E402
from vite_spina_disco_ant import gambo  # noqa: E402

ID = "vite_disco_ant"


def crea(variante="nuova"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    h = q["altezza_testa"]
    ogg = tornito(ID, gambo(q["diametro_filetto"] / 2, q["passo_filetto"], q["lunghezza"]) + [(5.3, 0), (5.3, h - 0.3), (0, h - 0.3)], 48)
    fondi(ogg, esagono(q["chiave"], 0.15, h))
    vesti(ogg, materiale("fosfatato", (0.09, 0.09, 0.095), 0.8, 0.5))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
