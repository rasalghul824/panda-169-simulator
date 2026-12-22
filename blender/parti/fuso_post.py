"""Fuso con un tratto dell'assale: resta fermo, il mozzo gli gira attorno.

Origine: asse ruota, faccia del mozzo su cui appoggia il tamburo. +Z = ruota, -X = alto, +Y = avanti.
"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import cilindro, estruso, fondi, rettangolo, sottrai, tornito  # noqa: E402
from minuteria import filetto, finisci, genera, quote  # noqa: E402

ID = "fuso_post"
SPALLA, DADO, PUNTA = -47.8, -6.0, 11.5
CRESTA = 1.0  # come dado_mozzo_post
PIATTO = -51.5


def crea(variante="nuovo"):
    q = quote(ID)
    r, rf, p, rg, s = q["diametro_fuso"] / 2 - 0.02, q["diametro_filetto"] / 2, q["passo_filetto"], q["diametro_flangia"] / 2, q["spessore_flangia"]
    ogg = tornito(ID, [(0, PIATTO - s - 25), (30, PIATTO - s - 25), (32, PIATTO - s), (rg, PIATTO - s), (rg, PIATTO - 0.03), (24, PIATTO - 0.03), (21.5, SPALLA), (r - 0.5, SPALLA), (r, SPALLA + 0.5), (r, DADO - 2),
                       (rf - 1, DADO - 0.6), *filetto(rf, p, DADO + 0.2, PUNTA - 1, DADO + CRESTA), (rf - 1.6, PUNTA), (0, PUNTA)], 96)
    sottrai(ogg, estruso("cava", rettangolo(rf - 2.2, rf + 3, -2.5, 2.5), DADO + 9, PUNTA + 3))
    # Braccio sotto l'asse: lascia libera la strada al perno del fermo anteriore, che esce da dietro.
    fondi(ogg, cilindro((26, 12, PIATTO - s - 20), (26, 150, PIATTO - s - 20), 19, 48, 1))
    return finisci(ogg, ((0.62, 0.20, 0.03), 0.0, 0.35), "vernice_scocca")

if __name__ == "__main__":
    genera(ID, crea)
