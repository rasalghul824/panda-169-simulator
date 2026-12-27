"""Vite a testa svasata che tiene il disco sul mozzo a ruota smontata. z=0 = piano della testa, filetto a -Z."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import math  # noqa: E402

import minuteria as M  # noqa: E402
from comune import chiudi, estruso, rifinisci, sottrai, tornito, vesti, materiale  # noqa: E402

ID = "vite_disco_ant"


def stella(raggio, z0, z1):
    """Impronta a sei lobi."""
    p = [(raggio * (0.86 + 0.14 * math.cos(6 * a)) * math.cos(a), raggio * (0.86 + 0.14 * math.cos(6 * a)) * math.sin(a)) for a in (2 * math.pi * i / 72 for i in range(72))]
    return estruso("stella", p, z0, z1)


def crea(variante="nuova"):
    q = M.quote(ID)
    r, p, n, rt = q["diametro_filetto"] / 2, q["passo_filetto"], q["lunghezza"], q["diametro_testa"] / 2
    collo = rt - r + 0.6
    prof = [(0, -n), (r - 1.1, -n), *M.filetto(r, p, -n + M.FASE - p / 2, -collo - 1.0, -n + M.FASE)]
    ogg = tornito(ID, [*prof, (r - 0.05, prof[-1][1] + 0.5), (r - 0.05, -collo), (rt, -0.6), (rt, -0.2), (rt - 0.2, 0), (0, 0)], 48)
    sottrai(ogg, stella(2.8, -3.2, 1))
    vesti(ogg, materiale("zinco", *(M.ZINCO if variante == "nuova" else ((0.35, 0.24, 0.16), 0.3, 0.8))))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
