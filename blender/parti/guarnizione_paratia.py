"""Spugna tra la scatola del riscaldatore e la paratia, con la finestra dell'aria e i due fori dei tubi. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import A, DX, D_TUBO, FUORI, SPUGNA, SU, SU_TUBI, Y_TUBI, Z_SPUGNA, asta, finito, fondi, genera, meno, piastra, scatola  # noqa: E402

ID = "guarnizione_paratia"


def crea(variante="nuova"):
    z0, z1 = Z_SPUGNA
    corpo = scatola(560.0, 692.0, -562.0, -486.5, z0, z1, 4.0)
    fondi(corpo, piastra([(-778.0, 416.0), (-728.0, 416.0), (-520.0, 561.0), (-520.0, 650.0), (-560.0, 690.0), (-600.0, 690.0), (-778.0, 520.0)], A(0, 0, z0 + 0.3), DX, SU, z1 - z0 - 0.6, 1.0))
    r = D_TUBO / 2 + 0.3
    vuoti = [scatola(FUORI[2] - 2, FUORI[3] + 2, FUORI[0] - 2, FUORI[1] + 2, z0 - 5, z1 + 5, 0)] + [asta(A(su, Y_TUBI, z0 - 5), A(su, Y_TUBI, z1 + 5), r, 40, 0.1) for su in SU_TUBI]
    if variante != "nuova":
        vuoti += [asta(A(su, y, z0 - 5), A(su, y, z1 + 5), r_, 9, 0.1) for su, y, r_ in ((690, -600, 9), (425, -776, 8), (600, -668, 11), (521, -575, 10))]
    meno(corpo, vuoti)
    return finito(ID, [(corpo, "spugna", SPUGNA if variante == "nuova" else ((0.16, 0.13, 0.09), 0.0, 1.0))])


if __name__ == "__main__":
    genera(ID, crea)
