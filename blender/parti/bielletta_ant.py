"""Bielletta della barra stabilizzatrice, distesa. z=0 = centro dello snodo alto, l'altro e' a -Z.

Perno alto verso -Y (linguetta dell'ammortizzatore), perno basso verso -X (occhio della barra): a 90 gradi tra loro.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, cilindro, crepe, fondi, materiale, posa, rifinisci, sottrai, tornito, unisci, vesti  # noqa: E402
from minuteria import FASE, filetto, genera, quote, sfera  # noqa: E402
from mathutils import Euler  # noqa: E402

ID = "bielletta_ant"
FONDO = 12.0  # dorso della scodella dietro il centro
VERSI = {0: Euler((math.radians(90), 0, 0)), 1: Euler((0, math.radians(-90), 0))}  # asse del tornito verso -Y e verso -X


def crea(variante="nuova"):
    q = quote(ID)
    L, rs, r, p = q["lunghezza"], q["diametro_scodella"] / 2, q["diametro_filetto"] / 2, q["passo_filetto"]
    punta = q["ingombro_perno"] - FONDO
    spalla = punta - q["lunghezza_filetto"]
    corpo = cilindro((0, 0, -4), (0, 0, -L + 4), q["diametro_asta"] / 2, 32, 0.2)
    for i, z in enumerate((0, -L)):
        fondi(corpo, posa(tornito("scodella", [(0, -FONDO), (rs - 2.5, -FONDO), (rs, -FONDO + 2.5), (rs, 8), (rs - 1, 9), (0, 9)], 64), (0, 0, z), VERSI[i]))
    vecchia = variante == "usurata"
    nero = materiale("vernice", (0.018, 0.018, 0.02), 0, 0.35) if not vecchia else materiale("vernice", (0.20, 0.13, 0.09), 0.2, 0.85)
    vesti(corpo, nero)
    for i, z in enumerate((0, -L)):
        u = posa(tornito("sede", [(0, -8.7), (8.5, -8.7), (8.5, 14), (0, 14)], 48), (0, 0, z), VERSI[i])
        vesti(u, nero)
        sottrai(corpo, u)
    tutti = [corpo]
    if vecchia:
        gomma = materiale("gomma", (0.1, 0.1, 0.09), 0, 0.9, *crepe("t_bielletta", 341, quante=90)[::-1])
    else:
        gomma = materiale("gomma", (0.025, 0.025, 0.027), 0, 0.6)
    e = q["chiave_esagonale"] / math.sqrt(3)
    for i, (z, nome) in enumerate(((0, "perno_alto"), (-L, "perno_basso"))):
        perno = tornito(nome, [*sfera(8, 45), (4.6, 9), (4.6, spalla - 5), (9, spalla - 4), (9, spalla), (r - 0.2, spalla),
                               *filetto(r, p, spalla + 0.4, punta - 0.3, punta - FASE), (r - 1, punta), (0, punta)], 48)
        sottrai(perno, tornito("brugola", [(0, punta - 5), (e, punta - 5), (e, punta + 3), (0, punta + 3)], 6))
        vesti(perno, materiale(nome, (0.68, 0.65, 0.55) if not vecchia else (0.36, 0.26, 0.18), 1.0, 0.35 if not vecchia else 0.6))
        cuffia = tornito("cuffia", [(8.9, 9.05), (rs - 1.5, 9.05), (rs - 1.5, 10.5), (rs - 3.5, 15), (6.8, spalla - 5.2), (4.85, spalla - 5.2), (4.85, spalla - 7.5), (rs - 6, 14)], 48)
        vesti(cuffia, gomma)
        tutti += [posa(perno, (0, 0, z), VERSI[i]), posa(cuffia, (0, 0, z), VERSI[i])]
    for o in tutti:
        chiudi(o)
    ogg = unisci(tutti, ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    genera(ID, crea)
