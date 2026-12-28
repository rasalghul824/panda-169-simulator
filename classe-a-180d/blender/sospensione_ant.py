"""Gamba molleggiata anteriore destra: dove sta (game/dati/sospensione_ant.json) e come si passa dal suo sistema a quello del disco.

Sistema della gamba, in mm: Z = lungo lo stelo verso l'alto, 0 all'estremita' bassa dell'ammortizzatore; X = verso la ruota; Y = in avanti.
I pezzi in alto (supporto, cuscinetto, tampone, cuffia, dado, duomo) hanno lo zero sullo spallamento dello stelo.
"""
import json
import math
from pathlib import Path

QUI = Path(__file__).resolve().parent.parent
POSTI = json.loads((QUI / "game/dati/sospensione_ant.json").read_text(encoding="utf-8"))
_x0, _z0, _g = POSTI["gamba"]
C, S = math.cos(math.radians(_g)), math.sin(math.radians(_g))
SU = (-C, 0.0, -S)       # lungo lo stelo, nel sistema del disco
RUOTA = (-S, 0.0, C)     # verso la ruota, di traverso allo stelo


def punto(lungo, fuori=0.0, avanti=0.0):
    """Dalla gamba al disco: quota lungo lo stelo, distanza verso la ruota, avanti."""
    return (_x0 + SU[0] * lungo + RUOTA[0] * fuori, avanti, _z0 + SU[2] * lungo + RUOTA[2] * fuori)


def matrice(lungo=0.0):
    """4x4 (liste, mm) che porta un pezzo dal sistema della gamba a quello del disco."""
    o = punto(lungo)
    return [[RUOTA[0], 0.0, SU[0], o[0]], [0.0, 1.0, 0.0, o[1]], [RUOTA[2], 0.0, SU[2], o[2]], [0.0, 0.0, 0.0, 1.0]]


def in_sede(ogg, lungo=0.0):
    """Sposta un oggetto di Blender (metri) dal sistema della gamba a quello del disco."""
    from mathutils import Matrix
    m = matrice(lungo)
    for r in m[:3]:
        r[3] *= 0.001
    ogg.data.transform(Matrix(m))
    return ogg
