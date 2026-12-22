"""Vite del disco con la spina che centra il cerchio. z=0 = appoggio dell'esagono sul disco, +Z = lato ruota."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import carica, chiudi, esporta, fondi, materiale, rifinisci, scena_vuota, tornito, vesti  # noqa: E402
from tubo_freno_ant import esagono  # noqa: E402

ID = "vite_spina_disco_ant"


def gambo(raggio, passo, lungo):
    """Filetto da -lungo a 0, col gambo liscio sotto la testa."""
    p = [(0, -lungo), (raggio - 1.1, -lungo)]
    z = -lungo + 0.7
    while z < -2 - passo:
        p += [(raggio - 0.1, z), (raggio - 0.62 * passo, z + passo / 2)]
        z += passo
    return p + [(raggio - 0.1, z), (raggio - 0.62 * passo, z + 0.6), (raggio - 0.62 * passo, 0)]


def crea(variante="nuova"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    e, rs = q["altezza_esagono"], q["diametro_spina"] / 2
    punta = q["lunghezza"] - q["lunghezza_filetto"]
    ogg = tornito(ID, gambo(q["diametro_filetto"] / 2, q["passo_filetto"], q["lunghezza_filetto"]) +
                  [(5.3, 0), (5.3, e - 0.3), (rs, e - 0.3), (rs, punta - q["lunghezza_punta"]), (1.8, punta - 0.5), (1.3, punta), (0, punta)], 48)
    fondi(ogg, esagono(q["chiave"], 0.15, e))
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
