"""Valvola avvitata, col sensore di pressione dentro il cerchio. z=0 = dove il dado appoggia sul cerchio, +Z = verso il cappuccio.

Il corpo del sensore si posa sul fondo del canale: nasce nel sistema del cerchio e si riporta in quello della valvola.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import freno_ant as F  # noqa: E402
import minuteria as M  # noqa: E402
from comune import chiudi, estruso, fondi, materiale, posa, rettangolo, rifinisci, tornito, unisci, vesti  # noqa: E402
from mathutils import Euler  # noqa: E402

ID = "valvola_ruota"


def crea(variante="nuova"):
    q = M.quote(ID)
    r, su, s = q["diametro_stelo"] / 2, q["sporgenza"], M.quote("cerchio_ant")["spessore_canale"]
    stelo = tornito("stelo", [(0, -s - 9), (r + 0.4, -s - 9), (r + 0.4, -s - 2.6), (7.6, -s - 2.6), (7.6, -s - 2.05), (r + 0.2, -s - 2.05), (r + 0.2, 0.2), (r, 0.8), (r, su - 11), (r - 0.9, su - 10), (r - 0.9, su - 1), (0, su - 1)], 40)
    fondi(stelo, tornito("rondella", [(0, 0.05), (7.6, 0.05), (7.6, 1.3), (0, 1.3)], 40))
    fondi(stelo, M.esagono(q["chiave_dado"], 0.9, 7.6))
    vesti(stelo, materiale("alluminio", (0.75, 0.75, 0.76), 1.0, 0.4))
    gomma = tornito("gomma", [(r + 0.25, -s - 2.0), (7.8, -s - 2.0), (7.8, -s - 0.05), (5.6, -s - 0.05), (5.6, -0.1), (r + 0.25, -0.1)], 40)
    vesti(gomma, materiale("gomma", (0.02, 0.02, 0.02), 0, 0.6))
    tappo = tornito("tappo", [(r - 0.8, su - 9.6), (r + 1.2, su - 9.6), (r + 1.2, su + 1), (r + 0.4, su + 2), (0, su + 2), (0, su - 0.8), (r - 0.8, su - 0.8)], 24)
    vesti(tappo, materiale("tappo", (0.03, 0.03, 0.03), 0, 0.4))
    r0, z0, g = F.POSTI["valvola"]
    l = q["lunghezza_sensore"] / 2
    x0 = M.quote("cerchio_ant")["diametro_calettamento"] / 2 - 17.3 + 2.0
    sensore = estruso("sensore", rettangolo(x0, x0 + q["altezza_sensore"], -l, l), -q["larghezza_sensore"] - 0.5, -0.5, 1.6)
    posa(sensore, (-r0, 0, -z0))
    posa(sensore, (0, 0, 0), Euler((0, math.radians(g), 0)))
    vesti(sensore, materiale("plastica", (0.03, 0.03, 0.03), 0, 0.5))
    for o in (stelo, gomma, tappo, sensore):
        chiudi(o)
    ogg = unisci([stelo, gomma, tappo, sensore], ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
