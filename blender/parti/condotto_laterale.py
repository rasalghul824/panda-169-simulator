"""Ramo dalla camera centrale alla bocchetta laterale e al diffusore del vetro della porta. In sede, lato destro. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from plancia import A, BOCCHETTE, CONDOTTO, FESSURA_LATO, RAMO, R_FORO, SU_BOCCHETTE, S_PL, T, TESTA, Y_FIANCO, Y_RAMO, asta, finito, fondi, genera, meno, scatola  # noqa: E402

ID = "condotto_laterale"


def crea(variante="buono"):
    s0, s1, z0, z1 = RAMO
    f0, f1, g0, g1 = FESSURA_LATO
    fine = Y_FIANCO - S_PL - 0.6
    o = scatola(s0, s1, Y_RAMO[0], Y_RAMO[1], z0, z1, 0.8)
    fondi(o, scatola(*TESTA, 2.0))
    fondi(o, scatola(f0, f1, TESTA[3] - 1, fine, g0, g1, 0.3))
    vuoti = [scatola(s0 + T, s1 - T, Y_RAMO[0] - 5, TESTA[2] + 5, z0 + T, z1 - T, 0), scatola(TESTA[0] + T, TESTA[1] - T, TESTA[2] + T, TESTA[3] - T, TESTA[4] + T, TESTA[5] - T, 1.0),
             scatola(f0 + T, f1 - T, TESTA[3] - 8, fine + 5, g0 + T, g1 - T, 0), asta(A(SU_BOCCHETTE, BOCCHETTE["destra"], 605), A(SU_BOCCHETTE, BOCCHETTE["destra"], 640), R_FORO, 72, 0.1)]
    return finito(ID, [(meno(o, vuoti), "plastica", CONDOTTO)])


if __name__ == "__main__":
    genera(ID, crea)
