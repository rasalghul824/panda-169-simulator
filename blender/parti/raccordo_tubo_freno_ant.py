"""Dado di raccordo del tubo rigido, con uno spezzone di tubo. z=0 = punta che entra nel tubo flessibile."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import carica, chiudi, cilindro, esporta, fondi, materiale, rifinisci, ruggine, scena_vuota, sottrai, tornito, unisci, uv_cubica, vesti  # noqa: E402
from tubo_freno_ant import esagono, filettato  # noqa: E402

ID = "raccordo_tubo_freno_ant"
SPEZZONE = 60.0


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    r, rt, n = q["diametro_filetto"] / 2, q["diametro_tubo_rigido"] / 2, q["lunghezza"]
    dado = tornito(ID, [(rt + 0.1, 1.2), (3.4, 0), *filettato(r, q["passo_filetto"], 8, 0.2), (r - 0.7, 8.8), (r - 0.7, 11), (5.2, 11), (5.2, n - 0.5), (4.8, n), (rt + 0.1, n)], 48)
    es = esagono(q["chiave"], 10, n - 0.6)
    sottrai(es, cilindro((0, 0, 5), (0, 0, n + 5), rt + 0.6, 48))
    fondi(dado, es)
    # Svasatura schiacciata tra dado e tubo flessibile, poi il tubo rigido.
    tubo = tornito("tubo", [(1.6, 0.1), (3.2, 0.1), (rt, 1.1), (rt, SPEZZONE), (1.6, SPEZZONE)], 32)
    if variante == "nuovo":
        vesti(dado, materiale("zinco", (0.72, 0.66, 0.45), 1.0, 0.3))
        vesti(tubo, materiale("tubo_rigido", (0.10, 0.12, 0.11), 0.4, 0.45))
    else:
        for o in (dado, tubo):
            uv_cubica(o, 25)
        t = ruggine("t_raccordo", (0.42, 0.38, 0.34), (0.35, 0.18, 0.10), 0.75, 51)
        vesti(dado, materiale("zinco", (0.4, 0.3, 0.2), 0.3, 0.85, immagine=t))
        vesti(tubo, materiale("tubo_rigido", (0.3, 0.2, 0.15), 0.2, 0.9, immagine=t))
    for o in (dado, tubo):
        chiudi(o)
    ogg = unisci([dado, tubo], ID)
    rifinisci(ogg, 35)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
