"""Filtro dell'aria: carta a pieghe con bordo morbido. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import A, BORDO_F, CARTA, DX, FH, FL, FP, QF, SEDE, SU, YF, ZF, finito, genera, lamiera, meno, piastra, scatola  # noqa: E402

ID = "filtro_aria"


def crea(variante="nuovo"):
    s = variante != "nuovo"
    bordo = scatola(SEDE + 0.05, SEDE + BORDO_F, YF - FL, YF + FL, ZF - FP, ZF + FP, 1.5)
    meno(bordo, [scatola(SEDE - 5, SEDE + BORDO_F + 5, YF - FL + 9, YF + FL - 9, ZF - FP + 9, ZF + FP - 9, 0)])
    # Pieghe: un foglio solo, spesso quanto serve a tornare col peso di catalogo.
    passo, alto, basso = QF["passo_pieghe"], SEDE + BORDO_F - 2.5, SEDE + BORDO_F - FH
    n = int((2 * FL - 20) / passo)
    y0, punti = YF - n * passo / 2, []
    for k in range(n):
        y = y0 + k * passo
        punti += [(y + 0.1 * passo, basso), (y + 0.4 * passo, alto - 0.6), (y + 0.6 * passo, alto - 0.6), (y + 0.9 * passo, basso)]
    foglio = piastra(lamiera(punti, 0.55), A(0, 0, ZF - FP + 9.05), DX, SU, 2 * FP - 18.1, 0)
    return finito(ID, [(bordo, "bordo", ((0.75, 0.33, 0.06), 0.0, 0.7)), (foglio, "carta", ((0.20, 0.18, 0.14), 0.0, 0.95) if s else CARTA)], 25)


if __name__ == "__main__":
    genera(ID, crea)
