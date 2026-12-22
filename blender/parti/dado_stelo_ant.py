"""Dado da 27 che stringe supporto e cuscinetto sullo stelo e trattiene la molla. z=0 = faccia d'appoggio."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import carica, chiudi, esporta, maschio, materiale, rifinisci, scena_vuota, sottrai, tornito, vesti  # noqa: E402

ID = "dado_stelo_ant"
FASE = 0.005  # gole in fase con le creste dello stelo, quando il dado e' in sede


def dado(nome, q, fase, colore):
    r, p, h, e = q["diametro_filetto"] / 2, q["passo_filetto"], q["altezza"], q["chiave"] / math.sqrt(3)
    ogg = tornito(nome, [(0, 0), (e - 1.6, 0), (e, 1), (e, h - 1), (e - 1.6, h), (0, h)], 6)
    sottrai(ogg, maschio(r - 0.725, p, -4 * p + fase, h + 6))
    for z, v in ((0, 1), (h, -1)):
        sottrai(ogg, tornito("invito", [(0, z - v), (r + 1.4, z - v), (r - 1.0, z + 1.4 * v), (0, z + 1.4 * v)], 48))
    vesti(ogg, materiale("zinco", colore, 1.0, 0.32))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    return dado(ID, q, FASE, (0.70, 0.66, 0.52))


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
