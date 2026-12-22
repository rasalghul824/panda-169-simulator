"""Dado flangiato del bullone del montante. z=0 = faccia d'appoggio, il dado e' verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import carica, chiudi, esporta, fondi, maschio, materiale, posa, rifinisci, scena_vuota, sottrai, tornito, vesti  # noqa: E402
from tubo_freno_ant import esagono  # noqa: E402

ID = "dado_montante_ant"
FASE = 0.39  # gole sfasate rispetto alla faccia: cadono sulle creste del bullone montato


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    r, p, h, rf = q["diametro_filetto"] / 2, q["passo_filetto"], q["altezza"], q["diametro_flangia"] / 2
    ogg = tornito(ID, [(0, 0), (rf - 0.4, 0), (rf, -0.4), (rf, -1.6), (0.88 * rf, -2.4), (0, -2.4)], 48)
    fondi(ogg, esagono(q["chiave"], -h, -1.2))
    sottrai(ogg, maschio(r - 0.62 * p, p, -h - 4 * p + FASE, 5))
    sottrai(ogg, posa(tornito("invito", [(0, -1.5), (r - 0.9, -1.5), (r + 1.6, 1), (0, 1)], 48), (0, 0, 0)))
    vesti(ogg, materiale("zinco", (0.70, 0.66, 0.52), 1.0, 0.32))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
