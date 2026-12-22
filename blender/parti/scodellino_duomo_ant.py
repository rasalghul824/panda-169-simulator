"""Scodellino gommato sopra il duomo. z=0 = spallamento dello stelo; il fondo poggia sul dado da 27."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import carica, chiudi, esporta, lamiera, materiale, rifinisci, scena_vuota, tornito, vesti  # noqa: E402

ID = "scodellino_duomo_ant"
FONDO = 31.34  # cima del dado da 27


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    linea = [(q["diametro_foro"] / 2, FONDO), (17, FONDO), (24, FONDO + q["profondita"]), (q["diametro"] / 2, FONDO + q["profondita"])]
    ogg = tornito(ID, lamiera(linea, q["spessore"]), 96)
    vesti(ogg, materiale("gomma", (0.03, 0.03, 0.032), 0, 0.55))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
