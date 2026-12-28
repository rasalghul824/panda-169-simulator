"""Alberino del freno di stazionamento: la vite che il motorino fa girare. Sta sempre nella pinza, il codolo esce da dietro. Nel sistema della pinza: z=0 = bocca del cilindro.

Disegno nostro, dal principio, come la madrevite.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import chiudi, estruso, fondi, materiale, rifinisci, tornito, vesti  # noqa: E402

ID = "alberino_freno_post"


def stella(raggio, z0, z1):
    """Codolo a sei lobi."""
    p = [(raggio * (0.90 + 0.10 * math.cos(6 * a)) * math.cos(a), raggio * (0.90 + 0.10 * math.cos(6 * a)) * math.sin(a)) for a in (2 * math.pi * i / 96 for i in range(96))]
    return estruso("stella", p, z0, z1, 0.4)


def crea(variante="nuovo"):
    q, pinza = M.quote(ID), M.quote("pinza_freno_post")
    r, p, fondo, dorso = q["diametro_vite"] / 2, q["passo_vite"], -pinza["profondita_cilindro"], -pinza["lunghezza_corpo"]
    s = q["spessore_collare"]
    f = M.filetto(r, p, fondo + s + 1.0, -q["punta"], -q["punta"] - 1.2)
    prof = [(0, dorso - 1), (r - 0.1, dorso - 1), (r - 0.1, fondo + 0.05), (q["diametro_collare"] / 2, fondo + 0.05), (q["diametro_collare"] / 2, fondo + s), (r - 0.6 * p, fondo + s), *f,
            (r - 0.62 * p - 0.4, -q["punta"]), (0, -q["punta"])]
    ogg = tornito(ID, prof, 64)
    fondi(ogg, stella(q["diametro_codolo"] / 2, dorso - q["lunghezza_codolo"], dorso - 0.5))
    nuovo = variante == "nuovo"
    vesti(ogg, materiale("acciaio", (0.55, 0.55, 0.57) if nuovo else (0.4, 0.33, 0.27), 1.0, 0.35 if nuovo else 0.6))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
