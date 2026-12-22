"""Punti comuni a assale, staffa e scocca posteriori. Sistema: +X = basso, +Y = avanti, +Z = ruota. Tutto in mm, auto sollevata."""
import math

from minuteria import quote

QA = quote("assale_post")
BOCCOLA = (-QA["alto_boccola"], QA["avanti_boccola"], -QA["dentro_boccola"])
# L'asse della boccola e' ad angolo retto col braccio: la punta esterna guarda indietro.
A = math.radians(QA["inclinazione_boccola"])
MOLLA = (-5.0, -QA["dentro_piatto"])                 # (avanti, ruota)
OCCHIO = (QA["basso_ammortizzatore"], -QA["indietro_ammortizzatore"])  # (basso, avanti)
LONGHERONE = (-148.0, -88.0)                         # facce del longherone in fondo
LINGUETTA = LONGHERONE[0] - QA["luce_ammortizzatore"]  # faccia verso l'ammortizzatore
FLANGIA = -61.55                                     # dorso della flangia del fuso


def gira(ogg):
    """Dal sistema della boccola (asse Z, +Y = via dal braccio) alla sua posizione sull'auto."""
    from comune import posa
    from mathutils import Euler
    return posa(ogg, BOCCOLA, Euler((A, 0, 0)))


def nella_scocca(u, v):
    """Punto (lungo l'asse, in avanti) del sistema della boccola -> (avanti, ruota)."""
    return BOCCOLA[1] + v * math.cos(A) - u * math.sin(A), BOCCOLA[2] + v * math.sin(A) + u * math.cos(A)
