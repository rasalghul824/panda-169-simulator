"""Dado di registro e bussola sferica: collegano il tirante del cavo alla leva della frizione. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comandi import DIETRO, FASE, OLTRE, PLASTICA, SNODO, ZINCO, asta, b, blocco, esagono, femmina, finito, genera, palla, posa, quote, sottrai  # noqa: E402
from mathutils import Vector  # noqa: E402

ID = "registro_frizione"


def crea(variante="nuovo"):
    q, c = quote(ID), SNODO["frizione"]
    r, e = q["diametro_filetto"] / 2, q["diametro_bussola"] / 2
    bussola = palla(c, e, 64)
    sottrai(bussola, blocco(c + DIETRO * -16, (20, 20, 10), 0))
    sottrai(bussola, blocco(c + DIETRO * 15.5, (20, 20, 10), 0))
    sottrai(bussola, asta(c - DIETRO * 30, c + DIETRO * 30, r + 0.15, 40, 0.1))
    if variante != "nuovo":   # solco dove il dado ha mangiato la plastica
        sottrai(bussola, blocco(c + Vector((0, 6, -5)), (2.2, 4, 3), 0.4))
    dado = esagono(q["chiave"], -6.05 - q["altezza"], -6.05)
    sottrai(dado, femmina(r, q["passo_filetto"], -6.05 - q["altezza"] - 3, -2, -OLTRE + FASE))
    posa(dado, b(c), b(DIETRO).to_track_quat("Z", "Y"))
    return finito(ID, [(bussola, "bussola", PLASTICA), (dado, "dado", ZINCO)])


if __name__ == "__main__":
    genera(ID, crea)
