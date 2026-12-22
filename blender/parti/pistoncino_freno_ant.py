"""Pistoncino a tazza della pinza. z=0 = bordo che spinge la pastiglia, il fondo e' a -Z."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comune import carica, esporta, materiale, rifinisci, ruggine, scena_vuota, tornito, uv_cubica, vesti  # noqa: E402

ID = "pistoncino_freno_ant"


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    r, n, ri = q["diametro"] / 2, q["lunghezza"], q["diametro"] / 2 - q["parete"]
    ogg = tornito(ID, [(ri + 0.8, 0), (r - 0.8, 0), (r, -0.8), (r, -2.5), (r - 1.2, -3), (r - 1.2, -5.5), (r, -6),  # gola della cuffia
                       (r, -n + 2), (r - 2, -n), (0, -n), (0, -n + q["spessore_fondo"]), (ri - 3, -n + q["spessore_fondo"]),
                       (ri, -n + q["spessore_fondo"] + 3), (ri, -0.8)], 96)
    if variante == "nuovo":
        vesti(ogg, materiale("cromo", (0.75, 0.75, 0.77), 1.0, 0.15))
    else:
        uv_cubica(ogg, 30)
        vesti(ogg, materiale("cromo", (0.5, 0.4, 0.35), 0.35, 0.6,
                             immagine=ruggine("t_corroso", (0.50, 0.49, 0.48), (0.30, 0.20, 0.14), 0.28, 11)))
    rifinisci(ogg)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
