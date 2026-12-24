"""Coperchio del filtro dell'aria: preme sul bordo del filtro e porta l'aria pulita verso la farfalla. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import CERNIERE, CIELO, FL, FP, GANCI, GIOCO, PLASTICA_NERA, S, SU_GANCI, TAGLIO, Y0, Y1, YF, Z0, Z1, ZF, Z_MURO, finito, fondi, genera, meno, scatola  # noqa: E402

ID = "coperchio_filtro"


def crea(variante="buono"):
    corpo = scatola(TAGLIO + GIOCO, CIELO, Y0, Y1, Z0, Z1, 9.0)
    for k in range(4):                              # nervature sopra il filtro, come nel disegno
        fondi(corpo, scatola(CIELO - 1.0, CIELO + 1.8, Y0 + 26, Y1 - 26, Z0 + 38 + 20 * k, Z0 + 43 + 20 * k, 0.6))
    for y in GANCI:
        fondi(corpo, scatola(SU_GANCI[1] - 6.0, SU_GANCI[1] - 2.0, y - 8, y + 8, Z0 - 4.5, Z0 + 3, 0.4))
    for k, y in enumerate(CERNIERE):
        if variante != "buono" and k == 0:
            continue
        fondi(corpo, scatola(569.0, 598.0, y - 7, y + 7, Z1 + 5.3, Z1 + 8.0, 0.4))
        fondi(corpo, scatola(594.0, 598.0, y - 7, y + 7, Z1 - 3, Z1 + 8.0, 0.4))
        fondi(corpo, scatola(569.0, 573.5, y - 7, y + 7, Z1 + 0.4, Z1 + 8.0, 0.4))
    preme = scatola(TAGLIO - 5, TAGLIO + 8, YF - FL + 5.5, YF + FL - 5.5, ZF - FP + 5.5, Z_MURO[1] + 8, 0.3)
    dietro = scatola(TAGLIO - 5.7, TAGLIO + 8.3, Y0 + S, Y1 - S, Z_MURO[1], Z1 - S, 0.4)
    alto = scatola(TAGLIO + 4.0, CIELO - S, Y0 + S, Y1 - S, Z0 + S, Z1 - S - 0.01, 6.0)
    meno(corpo, [preme, dietro, alto])
    return finito(ID, [(corpo, "plastica", PLASTICA_NERA)])


if __name__ == "__main__":
    genera(ID, crea)
