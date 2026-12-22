"""Cilindretto idraulico con due pistoncini, cuffie e spurgo.

Origine: asse ruota, faccia del mozzo su cui appoggia il tamburo. +Z = ruota, -X = alto, +Y = avanti.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, cilindro, come_fusione, fondi, materiale, normale_grana, posa, rifinisci, sottrai, tornito, unisci, uv_cubica, vesti  # noqa: E402
from minuteria import FASE, femmina, genera, quote  # noqa: E402
from mathutils import Euler  # noqa: E402

ID = "cilindretto_post"
Z = -28.0
PIATTO = -49.0      # faccia del piatto
DIETRO = -55.0      # fine degli attacchi, oltre il piatto
TUBO, SPURGO = 60.0, 77.0
CRESTA_TUBO = -47.2  # creste del raccordo con la punta a -46
TESTA_VITI = -51.5


def crea(variante="nuovo"):
    q = quote(ID)
    u, r, l, d = q["altezza_asse"], q["diametro_corpo"] / 2, q["lunghezza_corpo"] / 2, q["diametro_pistoncini"] / 2
    corpo = cilindro((-u, -l, Z), (-u, l, Z), r, 64, 1.5)
    fondi(corpo, cilindro((-u, -q["interasse_viti"] / 2, Z), (-u, -q["interasse_viti"] / 2, PIATTO - 1), 7.5, 40, 0.5))
    fondi(corpo, cilindro((-u, q["interasse_viti"] / 2, Z), (-u, q["interasse_viti"] / 2, PIATTO - 1), 7.5, 40, 0.5))
    for a in (TUBO, SPURGO):
        fondi(corpo, cilindro((-a, 0, Z - 3), (-a, 0, PIATTO - 1), 8.4, 40, 0.5))
    come_fusione(corpo, 0.8, 4, 9000)
    vecchio = variante == "perde"
    ghisa = materiale("ghisa", (0.40, 0.40, 0.41) if not vecchio else (0.20, 0.13, 0.09), 0.9 if not vecchio else 0.3, 0.5 if not vecchio else 0.35, normale_grana("n_cil", 0.1, 42))
    vesti(corpo, ghisa)

    def taglia(o):
        vesti(o, ghisa)
        sottrai(corpo, o)

    taglia(cilindro((-u, 0, PIATTO - 20), (-u, 0, PIATTO), 45, 48, 0.1))
    for a in (TUBO, SPURGO):
        o = cilindro((-a, 0, DIETRO), (-a, 0, PIATTO + 3), 7.4, 48, 0.4)
        vesti(o, ghisa)
        fondi(corpo, o)
    for y in (-1, 1):
        # Foro M6 cieco, in fase con la vite.
        y *= q["interasse_viti"] / 2
        n = 11.0
        taglia(posa(femmina(q["diametro_filetto_viti"] / 2, 1.0, PIATTO - 4, TESTA_VITI + n + 0.8, TESTA_VITI + n - FASE), (-u, y, 0)))
    taglia(cilindro((-u, -40, Z), (-u, 40, Z), d + 0.03, 64, 0.1))
    taglia(posa(femmina(q["diametro_filetto_tubo"] / 2, q["passo_filetto_tubo"], DIETRO - 3, -45.6, CRESTA_TUBO), (-TUBO, 0, 0)))
    taglia(cilindro((-TUBO, 0, -47), (-TUBO, 0, Z), 1.5, 24, 0.1))
    taglia(cilindro((-SPURGO, 0, DIETRO - 3), (-SPURGO, 0, -44), 3.0, 32, 0.1))
    chiudi(corpo)
    uv_cubica(corpo, 30)
    faccia = q["apertura_a_riposo"] / 2
    pistoni, cuffie = [], []
    for s in (-1, 1):
        giro = Euler((math.radians(-90 * s), 0, 0))
        pistoni.append(posa(tornito("pistone", [(0, 8), (d - 1, 8), (d, 9), (d, faccia - 7), (d - 3.5, faccia - 7), (d - 3.5, faccia - 0.5), (d - 4, faccia), (0, faccia)], 48), (-u, 0, Z), giro))
        cuffie.append(posa(tornito("cuffia", [(r - 3.6, l + 0.03), (r - 0.4, l + 0.03), (r - 0.4, l + 1.5), (r - 3, l + 4), (r - 2.6, l + 6), (d - 3.45, l + 8.2), (d - 3.45, l + 6.7), (d + 0.1, l + 4.6), (r - 4.6, l + 3)], 48), (-u, 0, Z), giro))
    bagnato = materiale("gomma", (0.03, 0.022, 0.014) if vecchio else (0.025, 0.025, 0.027), 0, 0.12 if vecchio else 0.6)
    vite = tornito("spurgo", [(0, DIETRO - 14), (1.5, DIETRO - 14), (2.6, DIETRO - 13), (2.6, DIETRO - 9), (4.6, DIETRO - 8.5), (4.6, DIETRO - 3), (2.9, DIETRO - 2.5), (2.9, -45), (1, -44.2), (0, -44.2)], 32)
    posa(vite, (-SPURGO, 0, 0))
    tutti = [corpo]
    for oggetti, m in ((pistoni, materiale("pistoncini", (0.62, 0.62, 0.63), 1.0, 0.25)), (cuffie, bagnato), ([vite], materiale("zinco", (0.70, 0.66, 0.52), 1.0, 0.32))):
        for o in oggetti:
            vesti(o, m)
            chiudi(o)
            tutti.append(o)
    ogg = unisci(tutti, ID)
    rifinisci(ogg, 38)
    return ogg

if __name__ == "__main__":
    genera(ID, crea)
