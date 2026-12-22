"""Dado da 32 della semiasse, con collare da ribadire. z=0 = faccia d'appoggio sul mozzo, dado verso +Z."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comune import estruso, fondi, rettangolo, ruggine, materiale, chiudi, rifinisci, sottrai, tornito, uv_cubica, vesti  # noqa: E402
from minuteria import ZINCO, esagono, femmina, finisci, genera, quote  # noqa: E402

ID = "dado_semiasse_ant"
CRESTA = 1.0  # come semiasse_ant: prima cresta oltre la faccia del mozzo


def crea(variante="nuovo"):
    q = quote(ID)
    r, p, h = q["diametro_filetto"] / 2, q["passo_filetto"], q["altezza"]
    rc, zc = q["diametro_collare"] / 2, h - q["altezza_collare"]
    ogg = esagono(q["chiave"], 0, zc)
    fondi(ogg, tornito("collare", [(0, zc - 2), (rc, zc - 2), (rc, h - 0.5), (rc - 0.5, h), (0, h)], 64))
    sottrai(ogg, femmina(r + 0.05, p, -3, h + 4, CRESTA))
    for z, v in ((0, -1), (h, 1)):
        sottrai(ogg, tornito("invito", [(0, z - 1.3 * v), (r - 1.1, z - 1.3 * v), (r + 1.2, z + v), (0, z + v)], 64))
    if variante == "nuovo":
        return finisci(ogg, ZINCO)
    # Il punto ribadito: il collare e' schiacciato e incrinato davanti alla cava.
    sottrai(ogg, estruso("ammaccatura", rettangolo(r + 0.6, rc + 3, -2.2, 2.2), zc + 1.2, h + 3))
    uv_cubica(ogg, 25)
    vesti(ogg, materiale("zinco", (0.4, 0.3, 0.2), 0.4, 0.8, immagine=ruggine("t_dado_semiasse", (0.45, 0.41, 0.36), (0.34, 0.18, 0.10), 0.5, 301)))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    genera(ID, crea)
