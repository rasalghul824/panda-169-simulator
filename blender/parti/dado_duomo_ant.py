"""Dado da 19 che fissa la gamba al duomo della scocca. z=0 = faccia d'appoggio."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import carica, esporta, scena_vuota  # noqa: E402
from dado_stelo_ant import dado  # noqa: E402

ID = "dado_duomo_ant"
FASE = -0.035


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    return dado(ID, q, FASE, (0.70, 0.70, 0.69))


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
