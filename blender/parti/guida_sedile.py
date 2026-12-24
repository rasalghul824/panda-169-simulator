"""Guida fissa del sedile: canale con due piedi avvitati al pianale. Origine sull'asse della guida, altezza e posizione dell'auto."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import A, GUIDA, SU, finito, fondi, foro, genera, meno, quote, scatola  # noqa: E402
from scocca import SU_PIEDE, S_PIEDE, Z_PIEDI  # noqa: E402

ID = "guida_sedile"
CANALE = (50.0, 74.0)                               # su: passa sopra i cavi stesi sul pavimento
SU_SLITTA = (53.5, 82.0)


def crea(variante="buona"):
    b0, b1 = CANALE
    z0, z1 = Z_PIEDI[0] - 45.0, Z_PIEDI[1] + 45.0
    o = scatola(b0, b1, -15.0, 15.0, z0, z1, 1.0)
    meno(o, [scatola(b0 + 2.5, b1 - 2.5, -12.0, 12.0, z0 - 9, z1 + 9, 0), scatola(b1 - 9, b1 + 9, -9.8, 9.8, z0 - 9, z1 + 9, 0)])
    for z, v in zip(Z_PIEDI, (-1, 1)):
        a, c = sorted((z + v * 21.0, z + v * 24.0))
        fondi(o, scatola(SU_PIEDE, SU_PIEDE + S_PIEDE, -14.0, 14.0, z - 25.0, z + 25.0, 0.4))
        fondi(o, scatola(SU_PIEDE + 0.5, b0 + 1.0, -13.0, 13.0, a, c, 0.3))
        meno(o, [foro(A(SU_PIEDE, 0, z), SU, 4.6, 9)])
        # Per arrivare alla vite con la bussola c'e' un varco nel canale.
        meno(o, [foro(A(60.0, 0, z), SU, 11.0, 30)])
    return finito(ID, [(o, "acciaio", GUIDA if variante == "buona" else ((0.27, 0.13, 0.06), 0.3, 0.9))])


if __name__ == "__main__":
    genera(ID, crea)
