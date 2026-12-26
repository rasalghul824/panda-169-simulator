"""Interni: sedili, poggiatesta, cinture, mobiletto, pannelli delle porte, cielo, mensola. Coordinate dell'auto; superfici in blender/superfici.py.

Dal manuale Fiat: sedile anteriore con viti M8 a 24 Nm, prima le davanti col sedile tutto indietro e poi le dietro; cinture con viti 7/16 a 40 Nm e una M8 a 20 Nm in basso. Sagome e posizioni sono ipotesi. Luci interne: codici dal manuale Fiat (E2510), lampade dal libretto.
`python3 blender/interni.py` scrive game/dati/interni.json.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
from superfici import *  # noqa: E402,F401,F403
from superfici import A, DX, GIOCO, IND, M, SU, SX, Vector, pelle, quote, verso_y  # noqa: E402
from scocca import PIEDI_SEDILE, SU_PIEDE, VITI_SEDILE  # noqa: E402
from elettrico import G10, G40, P50  # noqa: E402
from cellula import scrivi  # noqa: E402

TESSUTO = ((0.10, 0.12, 0.17), 0.0, 0.95)
GUIDA = ((0.18, 0.18, 0.19), 0.8, 0.4)
RIVESTIMENTO = ((0.13, 0.135, 0.15), 0.0, 0.8)
CHIARO = ((0.30, 0.29, 0.27), 0.0, 0.95)
NASTRO = ((0.05, 0.05, 0.055), 0.0, 0.9)
QS, QP = quote("sedile_ant"), quote("sedile_post")
D_SEDILE = 340.0
CORSA_SEDILE, INDIETRO = QS["corsa"], 45.0          # quasi tutta in avanti: dietro c'e' il gradino del pianale
RECLINA, RECLINA_P = QS["reclinazione"], QP["reclinazione"]
PIEDE_SCH = (250.0, 1385.0)                         # su, z: base dello schienale davanti, sul suo asse
PIEDE_SCH_P = (430.0, 2040.0)                       # dietro
PERNO_SCH_P = A(400.0, M, 2010.0)                   # lo schienale dietro si ribalta in avanti


def su_schienale(piede, gradi, h, avanti=0.0):
    """Punto a distanza h lungo lo schienale, spostato in avanti."""
    a = math.radians(gradi)
    return piede[0] + h * math.cos(a) + avanti * math.sin(a), piede[1] + h * math.sin(a) - avanti * math.cos(a)


# Cintura davanti: nastro contro il montante centrale.
SOTTO_VITE, FONDO_C = 80.0, 84.0                    # profondita' sotto la pelle: testa delle viti, nastro
Z_CINTURA = 1334.0
VITI_CINTURA = [(80.0, Z_CINTURA), (1010.0, Z_CINTURA)]     # 7/16: arrotolatore e rinvio alto
VITE_BASSA = (35.0, 1440.0)                         # M8, sul sottoporta


def sulla_cintura(su, z, p):
    return A(su, pelle(z, su) - p, z)


def specchio(p):
    return Vector((p.x, 2 * M - p.y, p.z))


def sedi():
    zero = Vector((0, 0, 0))
    lati = (("destro", False), ("sinistro", True))
    out = [(i, i, zero, None, False) for i in ("schienale_post", "sedile_post", "mobiletto", "cielo_tetto", "mensola_bagagli", "plafoniera_ant", "plafoniera_bagagliaio", "tappeto_pavimento", "mostrina_tunnel", "presa_accendisigari", "accendisigari")]
    x = G10.v                                       # siluro lungo da destra a sinistra
    out += [("lampada_c5w plafoniera", "lampada_c5w", G10.p(0, 0, -6.0), (x, DX, x.cross(DX)), False)]
    out += [("lampada_w5w bagagliaio", "lampada_w5w", G40.p(0, -22.0, 9.0), (SU, G40.v, SU.cross(G40.v)), False)]
    for i in ("sedile_ant", "cintura_ant", "pannello_porta_ant", "pannello_porta_post"):
        out += [(f"{i} {n}", i, zero, None, s) for n, s in lati]
    for n, s in lati:
        q = specchio if s else (lambda p: p)
        out += [(f"guida_sedile {n} {k}", "guida_sedile", q(A(0, y, 0)), None, False) for k, y in enumerate(PIEDI_SEDILE)]
        su, z = su_schienale(PIEDE_SCH, RECLINA, QS["altezza_schienale"] + 2.0)
        inclina = lambda g: ((SU * math.cos(math.radians(g)) + IND * math.sin(math.radians(g))))  # noqa: E731
        out += [(f"poggiatesta davanti {n}", "poggiatesta", q(A(su, M + D_SEDILE, z)), base_poggiatesta(inclina(RECLINA)), False)]
        su, z = su_schienale(PIEDE_SCH_P, RECLINA_P, QP["altezza_schienale"] + 2.0)
        out += [(f"poggiatesta dietro {n}", "poggiatesta", q(A(su, M + 300.0, z)), base_poggiatesta(inclina(RECLINA_P)), False)]
        for k, p in enumerate(VITI_SEDILE):
            out += [(f"vite_sedile {'davanti' if k % 2 == 0 else 'dietro'} {n} {k // 2}", "vite_sedile", q(p), verso_y(SU), False)]
        v = DX if s else SX
        out += [(f"vite_cintura {n} {k}", "vite_cintura", q(sulla_cintura(su, z, SOTTO_VITE)), verso_y(v), False) for k, (su, z) in enumerate(VITI_CINTURA)]
        out += [(f"vite_sedile cintura {n}", "vite_sedile", q(sulla_cintura(*VITE_BASSA, SOTTO_VITE)), verso_y(v), False)]
    import rivestimenti
    import scorta
    return out + rivestimenti.sedi() + scorta.sedi()


def base_poggiatesta(alto):
    """Il pezzo nasce dritto, in coordinate dell'auto: qui lo si inclina come lo schienale."""
    return [-alto, DX.copy(), (-alto).cross(DX)]


def moti():
    r = lambda p: [round(c, 3) for c in p]  # noqa: E731
    return {"corsa_sedile": [CORSA_SEDILE - INDIETRO, INDIETRO], "perno_schienale": r(PERNO_SCH_P), "ribalta": 97.0}


if __name__ == "__main__":
    scrivi("interni", sedi(), moti())
