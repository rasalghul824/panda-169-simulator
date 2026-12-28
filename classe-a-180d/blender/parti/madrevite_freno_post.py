"""Vite e madrevite del freno di stazionamento, dentro il pistoncino. z=0 = faccia che spinge il pistoncino, il resto a -Z.

Disegno nostro, dal principio. La vite e' un pezzo a parte, alberino_freno_post: qui il foro e' liscio, perche' le due filettature nel gioco non girano in fase.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import chiudi, cilindro, materiale, rettangolo, estruso, rifinisci, sottrai, tornito, vesti  # noqa: E402

ID = "madrevite_freno_post"


def crea(variante="nuova"):
    q = M.quote(ID)
    r, n, rv = q["diametro_esterno"] / 2, q["lunghezza"], M.quote("alberino_freno_post")["diametro_vite"] / 2
    ogg = tornito(ID, [(0, 0), (r - 1.5, 0), (r, -1.5), (r, -6), (r - 2, -7), (r - 2, -n + 0.8), (r - 2.8, -n), (0, -n)], 64)
    for s in (-1, 1):  # due piani: non la lasciano girare nel pistoncino
        sottrai(ogg, estruso("piano", rettangolo(*sorted((s * (r - 1.0), s * (r + 4))), -r - 2, r + 2), -8, 2))
    sottrai(ogg, cilindro((0, 0, -n - 3), (0, 0, 3), rv + 0.15, 48, 0.1))
    nuova = variante == "nuova"
    vesti(ogg, materiale("acciaio", (0.55, 0.55, 0.57) if nuova else (0.4, 0.33, 0.27), 1.0, 0.35 if nuova else 0.6))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
