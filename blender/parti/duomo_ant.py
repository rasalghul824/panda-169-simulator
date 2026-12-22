"""Tratto di scocca attorno al foro dell'ammortizzatore. z=0 = spallamento dello stelo."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import carica, chiudi, esporta, lamiera, materiale, rifinisci, scena_vuota, tornito, vesti  # noqa: E402

ID = "duomo_ant"
SOTTO = 45.92  # il supporto preme qui


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    rr = q["diametro_rialzo"] / 2
    linea = [(q["diametro_foro"] / 2, SOTTO), (rr - 1, SOTTO), (rr + 1, SOTTO - 1.5), (rr + 6, SOTTO - 11), (rr + 9, SOTTO - 12.5), (q["diametro_tratto"] / 2, SOTTO - 12.5)]
    ogg = tornito(ID, lamiera(linea, q["spessore"]), 128)
    vesti(ogg, materiale("vernice_scocca", (0.62, 0.20, 0.03), 0.0, 0.35))
    chiudi(ogg)
    rifinisci(ogg, 30)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
