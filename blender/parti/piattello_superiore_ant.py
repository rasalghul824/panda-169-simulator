"""Piattello superiore della molla. z=0 = piano su cui spinge la molla, alla quota dello spallamento dello stelo."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import carica, chiudi, esporta, fondi, lamiera, materiale, rifinisci, ruggine, scena_vuota, tornito, uv_cubica, vesti  # noqa: E402

ID = "piattello_superiore_ant"
SEDE = 22.68  # raggio del collare che tiene il cuscinetto


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    s, h, rc = q["spessore"], q["altezza_centraggio"], q["diametro_centraggio"] / 2
    linea = [(q["diametro_foro"] / 2, -h), (rc - 3, -h), (rc, -h + 2.2), (rc + 1.3, 0), (q["diametro"] / 2, 0)]
    ogg = tornito(ID, lamiera(linea, s), 128)
    fondi(ogg, tornito("collare", [(SEDE, -h + s - 0.5), (SEDE + 2.6, -h + s - 0.5), (SEDE + 2.6, 5.5), (SEDE + 2, 6.2), (SEDE + 0.4, 6.2), (SEDE, 5.8)], 96))
    if variante == "nuovo":
        vesti(ogg, materiale("zinco", (0.62, 0.61, 0.57), 1.0, 0.42))
    else:
        uv_cubica(ogg, 40)
        vesti(ogg, materiale("zinco", (0.4, 0.3, 0.2), 0.3, 0.85, immagine=ruggine("t_piattello_sup", (0.45, 0.42, 0.37), (0.35, 0.19, 0.10), 0.5, 181)))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
