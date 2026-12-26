"""Ruotino di scorta nel bagagliaio, sdraiato sul pianale con la faccia esterna in giu'; dentro il cerchio il contenitore degli attrezzi, sopra tutto il coperchio rigido.

Dal libretto (Panda Classic, la 169 dal 2009): si alza il rivestimento del bagagliaio, si allenta il fermo, si toglie il contenitore, poi la ruota. Misure della gomma dal libretto.
Dove sta di preciso e quanto e' alto il coperchio sono ipotesi: nel pianale di qui, sotto c'e' il silenziatore e una vasca non ci sta.
"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
from superfici import A, GIOCO, M, quote  # noqa: E402

Q_RS, Q_FR, Q_CA = quote("ruota_scorta"), quote("fermo_ruota_scorta"), quote("contenitore_attrezzi")
ZR = 2402.0                                         # centro della ruota
SU_PIANO = 195.4                                    # sopra il bordo della coda
MEZZO = SU_PIANO + Q_RS["larghezza"] / 2
SOPRA_GOMMA = SU_PIANO + Q_RS["larghezza"]
APPOGGIO = MEZZO - 40.0                             # faccia interna del disco, che qui guarda in su
FONDO_CA = APPOGGIO + 0.2                           # il contenitore posa sul disco
SOTTO_POMELLO = FONDO_CA + Q_CA["altezza"] - 24.0
SU_COPERCHIO = SOPRA_GOMMA + 0.6


def centro(su):
    return A(su, M, ZR)


def sedi():
    from superfici import Vector
    return [(i, i, Vector((0, 0, 0)), None, False) for i in ("ruota_scorta", "fermo_ruota_scorta", "contenitore_attrezzi", "cric")]
