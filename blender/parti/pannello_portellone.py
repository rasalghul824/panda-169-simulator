"""Pannello interno del portellone: lastra che segue la lamiera e gobba davanti a serratura, motorino e fili, con la fessura per lo scontrino. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import portellone_comune as T  # noqa: E402
from porte import A, AV, Dietro, GIOCO, IND, M, box, finito, fondi, foro, genera, meno, ritaglio, scatola, tondo, z_portellone  # noqa: E402
from auto import asta  # noqa: E402

ID = "pannello_portellone"


def crea(variante="buono"):
    p0, p1 = T.PANNELLO_P
    s = p1 - p0
    a, b, d0, d1, z = T.GOBBA
    o = ritaglio(Dietro, tondo(box(-586.0, 614.0, 586.0, 876.0), 20.0), p0, p1)
    g = scatola(a, b, M + d0, M + d1, z, 2790.0, 3.0)
    meno(g, [Dietro.lastra(-60.0, p0 + 0.2, box(-700.0, 560.0, 700.0, 920.0))])
    fondi(o, g)
    meno(o, [scatola(a + s, b - s, M + d0 + s, M + d1 - s, z + s, 2830.0, 2.0)])
    meno(o, [scatola(590.0, 664.0, M - 12.0, M + 12.0, 2680.0, 2790.0, 0)])          # entra il braccio dello scontrino
    for su, d in T.VITI_PAN:                        # appoggi piani delle due viti
        c = T.borchia(su, d) - GIOCO
        fondi(o, asta(A(su, M + d, c - T.S_ORECCHIA), A(su, M + d, c), 9.5, 40, 0.2))
        meno(o, [asta(A(su, M + d, c - T.S_ORECCHIA - 9.0), A(su, M + d, c - T.S_ORECCHIA), 9.4, 40, 0)])
        meno(o, [foro(A(su, M + d, c), AV, 3.5, 12)])
    for su, d in T.BOTTONI:
        q = T.sotto_bottone(su, d)
        fondi(o, asta(q + IND * GIOCO, A(su, M + d, z_portellone(su, d) - p0 - 1.3), 10.5, 40, 0.2))
        meno(o, [asta(q - IND * 9.0, q + IND * GIOCO, 10.4, 40, 0)])
        meno(o, [foro(q, IND, 3.8, 12)])
    if variante != "buono":
        su, d = T.BOTTONI[1]
        meno(o, [scatola(su - 3.0, su + 60.0, M + d - 14.0, M + d + 1.5, 2600.0, 2800.0, 0)])
    return finito(ID, [(o, "plastica", ((0.11, 0.11, 0.12), 0.0, 0.8))])

if __name__ == "__main__":
    genera(ID, crea)
