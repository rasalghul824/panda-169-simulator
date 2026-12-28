"""Pistoncino posteriore: chiuso davanti, dove spinge la pastiglia (z=0), aperto dietro per la madrevite del freno di stazionamento."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import chiudi, estruso, materiale, rettangolo, rifinisci, sottrai, tornito, uv_cubica, vesti  # noqa: E402

ID = "pistoncino_freno_post"


def crea(variante="nuovo"):
    q = M.quote(ID)
    r, n, ri, f, w = q["diametro"] / 2, q["lunghezza"], q["diametro_cavita"] / 2, q["spessore_fronte"], q["larghezza_intagli"] / 2
    ogg = tornito(ID, [(0, -1.2), (r - 6, -1.2), (r - 5.4, 0), (r - 0.8, 0), (r, -0.8), (r, -2.2), (r - 1.3, -2.7), (r - 1.3, -5.0), (r, -5.5), (r, -n + 1.5), (r - 1.5, -n),
                       (ri + 0.8, -n), (ri, -n + 0.8), (ri, -f - 2), (ri - 2, -f), (0, -f)], 96)
    for s in (-1, 1):  # intagli dell'attrezzo
        sottrai(ogg, estruso("intaglio", rettangolo(*sorted((s * 8.0, s * (r + 3))), -w, w), -2.0, 5))
    nuovo = variante == "nuovo"
    if not nuovo:
        uv_cubica(ogg, 30)
    vesti(ogg, materiale("cromo", (0.75, 0.75, 0.77) if nuovo else (0.5, 0.4, 0.35), 1.0 if nuovo else 0.4, 0.15 if nuovo else 0.6))
    chiudi(ogg)
    rifinisci(ogg)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
