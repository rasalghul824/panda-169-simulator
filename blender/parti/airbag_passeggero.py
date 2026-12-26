"""Airbag del passeggero (Q11): scatola con la flangia, cuscino ripiegato, sportello nella plancia, spina a destra. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import presa  # noqa: E402
from plancia import A, DX, FINESTRA_AIRBAG, GRIGIO_PLANCIA, MODULO_AIRBAG, SU, VITI_AIRBAG, Z_FACCIA, asta, finito, fondi, genera, meno, scatola  # noqa: E402

ID = "airbag_passeggero"


def crea(variante="buono"):
    s0, s1, y0, y1, z0, z1 = MODULO_AIRBAG
    o = scatola(s0, s1, y0, y1, z0, z1, 1.0)
    meno(o, [scatola(s0 + 1.8, s1 - 1.8, y0 + 1.8, y1 - 1.8, z0 + 20.0, z1 + 9.0, 0)])
    fondi(o, scatola(s1 - 2.0, s1 + 2.0 - 0.1, y0 - 18.0, y1 + 18.0, 632.0, z1 - 1.0, 0.5))
    meno(o, [scatola(s1 - 5.0, s1 + 0.05, y0 - 30.0, y0 - 0.0 + 0.0 - 0.3, 600.0, 700.0, 0), scatola(s1 - 5.0, s1 + 0.05, y1 + 0.3, y1 + 30.0, 600.0, 700.0, 0)])
    meno(o, [asta(A(s1 - 8.0, y, z), A(s1 + 9.0, y, z), 3.4, 28, 0) for z, y in VITI_AIRBAG])
    fondi(o, presa("Q11", 8.6))
    pieghe = scatola(s0 + 2.0, s1 - 2.0, y0 + 2.0, y1 - 2.0, z0 + 20.2, z1 - 4.0, 2.0)
    meno(pieghe, [scatola(s0 + 9.0 + 11.0 * k, s0 + 10.6 + 11.0 * k, y0 - 5.0, y1 + 5.0, z1 - 12.0, z1 + 5.0, 0) for k in range(5)])
    w0, w1, a, b = FINESTRA_AIRBAG
    porta = scatola(w0 + 1.5, w1 - 1.5, a + 1.5, b - 1.5, Z_FACCIA - 2.8, Z_FACCIA - 0.1, 0.8)
    for s in (s0 + 1.0, s1 - 4.0):                  # due labbri che la agganciano alla scatola
        fondi(porta, scatola(s, s + 2.4, y0 + 10.0, y1 - 10.0, z1 + 0.2, Z_FACCIA - 2.0, 0))
    if variante != "buono":
        meno(porta, [scatola(w0 + 20.0, w0 + 21.2, a - 5.0, a + 90.0, 670.0, 700.0, 0)])
    return finito(ID, [(o, "scatola", ((0.50, 0.50, 0.51), 0.9, 0.5)), (pieghe, "cuscino", ((0.80, 0.79, 0.74), 0.0, 0.9)), (porta, "sportello", GRIGIO_PLANCIA)])


if __name__ == "__main__":
    genera(ID, crea)
