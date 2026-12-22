"""Anello elastico che ferma il cuscinetto nel montante. Origine a meta' spessore, asse Z, apertura verso +X."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comune import carica, chiudi, esporta, estruso, materiale, rifinisci, scena_vuota, vesti  # noqa: E402

ID = "anello_cuscinetto_ant"


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    re, ri, s = q["diametro_esterno"] / 2, q["diametro_interno"] / 2, q["spessore"] / 2
    a = math.asin(q["apertura"] / 2 / ri)
    angoli = [a + (2 * math.pi - 2 * a) * i / 120 for i in range(121)]
    contorno = [(re * math.cos(t), re * math.sin(t)) for t in angoli] + [(ri * math.cos(t), ri * math.sin(t)) for t in reversed(angoli)]
    ogg = estruso(ID, contorno, -s, s, 0.2)
    vesti(ogg, materiale("acciaio_molle", (0.16, 0.16, 0.17), 1.0, 0.38))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
