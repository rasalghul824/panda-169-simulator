"""Dado da 32 del mozzo posteriore, con collare. Origine propria: faccia d'appoggio in z=0, dado verso +Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import fondi, sottrai, tornito  # noqa: E402
from minuteria import ZINCO, esagono, femmina, finisci, genera, quote  # noqa: E402

ID = "dado_mozzo_post"
CRESTA = 1.0  # prima cresta del fuso oltre l'anello del cuscinetto


def crea(variante="nuovo"):
    q = quote(ID)
    r, p, h = q["diametro_filetto"] / 2, q["passo_filetto"], q["altezza"]
    rc, zc = q["diametro_collare"] / 2, h - q["altezza_collare"]
    ogg = esagono(q["chiave"], 1.5, zc)
    fondi(ogg, tornito("rondella", [(0, 0), (20.6, 0), (21, 0.4), (21, 2.2), (20.4, 2.8), (0, 2.8)], 64))
    fondi(ogg, tornito("collare", [(0, zc - 2), (rc, zc - 2), (rc, h - 0.5), (rc - 0.5, h), (0, h)], 64))
    sottrai(ogg, femmina(r + 0.05, p, -3, h + 4, CRESTA))
    for z, v in ((0, -1), (h, 1)):
        sottrai(ogg, tornito("invito", [(0, z - 1.3 * v), (r - 1.1, z - 1.3 * v), (r + 1.2, z + v), (0, z + v)], 64))
    return finisci(ogg, ZINCO)

if __name__ == "__main__":
    genera(ID, crea)
