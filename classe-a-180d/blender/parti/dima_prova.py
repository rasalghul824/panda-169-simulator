"""Supporto di prova: una flangia su una colonna, per reggere il disco finche' non c'e' il mozzo. Non e' un pezzo dell'auto.

Z = asse del disco, z=0 = faccia d'appoggio. In piedi: -X e' l'alto (come i pezzi montati nel gioco).
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import chiudi, estruso, fondi, materiale, posa, rettangolo, rifinisci, sottrai, tornito, vesti  # noqa: E402

ID = "dima_prova"
PRESA = {"vite": 35.0, "disco": 8.0}  # lunghezza della vite di prova e spessore che attraversa prima della flangia


def crea(variante="nuova"):
    q = M.quote(ID)
    r, s, c, hc = q["diametro_flangia"] / 2, q["spessore_flangia"], q["diametro_centraggio"] / 2, q["altezza_centraggio"]
    ogg = tornito(ID, [(0, -s), (r - 1, -s), (r, -s + 1), (r, -1.5), (r - 1.5, 0), (c, 0), (c, hc - 2), (c - 2, hc), (0, hc)], 96)
    # canna che esce dietro, colonna e piede
    fondi(ogg, tornito("canna", [(0, -86), (32, -86), (34, -84), (34, -s + 2), (0, -s + 2)], 64))
    alto = q["altezza_asse"]
    fondi(ogg, estruso("colonna", rettangolo(20, alto - 6, -30, 30), -84, -52, 1.5))
    fondi(ogg, estruso("piede", rettangolo(alto - 12, alto, -90, 90), -160, 30, 1.5))
    raggio, passo = q["diametro_filetto"] / 2 + 0.1, q["passo_filetto"]  # 0,1 mm di gioco, come in un foro vero
    for i in range(int(q["numero_fori"])):
        a = 2 * math.pi * i / q["numero_fori"]
        # creste del foro in fase con la vite: la sua punta sta a disco - lunghezza
        f = M.femmina(raggio, passo, -s - 3, 3, PRESA["disco"] - PRESA["vite"] + M.FASE)
        posa(f, (q["interasse_fori"] / 2 * math.cos(a), q["interasse_fori"] / 2 * math.sin(a), 0))
        sottrai(ogg, f)
    vesti(ogg, materiale("vernice", (0.03, 0.16, 0.42), 0.0, 0.4))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
