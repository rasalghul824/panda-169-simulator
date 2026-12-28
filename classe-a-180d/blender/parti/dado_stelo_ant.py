"""Dado dello stelo: stringe il supporto e trattiene la molla. z=0 = faccia d'appoggio, il dado va verso +Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import ammortizzatore_ant as A  # noqa: E402
import minuteria as M  # noqa: E402
from comune import chiudi, fondi, materiale, rifinisci, sottrai, tornito, vesti  # noqa: E402

ID = "dado_stelo_ant"


def crea(variante="nuovo"):
    q = M.quote(ID)
    r, p, h = q["diametro_filetto"] / 2, q["passo_filetto"], q["altezza"]
    ogg = M.esagono(q["chiave"], 0, h)
    fondi(ogg, tornito("flangia", [(0, 0), (q["chiave"] / 2 + 2.5, 0), (q["chiave"] / 2 + 3, 0.6), (q["chiave"] / 2 + 3, 2), (q["chiave"] / 2 + 1, 3.2), (0, 3.2)], 64))
    appoggio = M.quote("supporto_ammortizzatore_ant")["altezza_bussola"]
    sottrai(ogg, M.femmina(r + 0.1, p, -4, h + 6, A.CRESTA - appoggio))
    for z, v in ((0, 1), (h, -1)):
        sottrai(ogg, tornito("invito", [(0, z - 1.2 * v), (r + 1.4, z - 1.2 * v), (r - 1.0, z + 1.2 * v), (0, z + 1.2 * v)], 48))
    vesti(ogg, materiale("zinco", *(M.ZINCO if variante == "nuovo" else ((0.35, 0.24, 0.16), 0.3, 0.8))))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
