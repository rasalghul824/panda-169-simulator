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


# --- Braccio, barra e bielletta ---------------------------------------------------------------------------------------
SFERA = (POSTI["sfera"][0], 0.0, POSTI["sfera"][1])
_p = math.radians(POSTI["perno_sfera"])
PERNO = (-math.cos(_p), 0.0, math.sin(_p))  # il perno della sfera: in alto e verso la ruota
MEZZERIA = -776.5   # piano di mezzo dell'auto, z nel sistema del disco (impianto.json: -783,5 dal piano di mezzo della gomma)


def sul_perno(t):
    """Punto a t mm dal centro della sfera, lungo il perno."""
    return tuple(SFERA[k] + PERNO[k] * t for k in range(3))


def bielletta():
    """Centri delle due sferette a ruota sollevata: basso, alto."""
    s, b = POSTI["bielletta"]["sporge"], POSTI["barra"]
    a = json.loads((QUI / "game/dati/parti/ammortizzatore_ant.json").read_text(encoding="utf-8"))["quote"]
    x, y, z = b["fine"]
    return (x, y, z + b["mezza_fine"] + s), punto(a["quota_attacco_barra"]["valore"], -2.0 - s, -a["distanza_attacco_barra"]["valore"])


def lungo_verso(ogg, origine, verso):
    """Porta un pezzo fatto lungo Z (metri, origine nel suo zero) su un punto e un verso. mm."""
    from mathutils import Matrix, Vector
    m = Matrix.Translation(Vector(origine) * 0.001) @ Vector(verso).to_track_quat("Z", "Y").to_matrix().to_4x4()
    ogg.data.transform(m)
    return ogg
