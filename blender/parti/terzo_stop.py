"""Terzo stop (F40) dietro il lunotto, in alto: scatola con la cornice sulla lamiera interna e la lente rossa. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import portellone_comune as T  # noqa: E402
from porte import GIOCO, foro, A, AV, Dietro, IND, M, asta, box, finito, fondi, genera, meno, ritaglio, scatola, z_portellone  # noqa: E402
from elettrico import terna_porta, tondo, trasparente  # noqa: E402

ID = "terzo_stop"


def lampada():
    """Fondo dello zoccolo della W5W, che guarda indietro."""
    su = (T.F40[0] + T.F40[1]) / 2
    return A(su, M, z_portellone(su, 0.0) - 38.0)


def crea(variante="buono"):
    s0, s1, m = T.F40
    from porte import tondo as arrotonda
    fuori = arrotonda(box(-m, s0, m, s1), 5.0)
    o = ritaglio(Dietro, fuori, 8.1, 43.0)
    fondi(o, ritaglio(Dietro, arrotonda(box(-m - 12.0, s0, m + 12.0, s1 + 13.5), 5.0), 40.15, 43.0))
    meno(o, [ritaglio(Dietro, fuori.buffer(-2.0), 0.0, 41.0)])
    for su, d in T.VITI_F40:                        # due appoggi piani per le viti
        c = T.borchia(su, d) - GIOCO
        piano = asta(A(su, M + d, c - T.S_ORECCHIA), A(su, M + d, c), 8.0, 40, 0.2)
        meno(piano, [ritaglio(Dietro, box(d - 20.0, su - 20.0, d + 20.0, su + 20.0), 30.0, 40.15)])     # segue la lamiera, che qui e' inclinata
        fondi(o, piano)
        meno(o, [asta(A(su, M + d, c), A(su, M + d, c + 9.0), 9.6, 40, 0), asta(A(su, M + d, c - T.S_ORECCHIA - 9.0), A(su, M + d, c - T.S_ORECCHIA), 6.6, 40, 0), foro(A(su, M + d, c), AV, 3.4, 12)])
    p = lampada()
    fondi(o, asta(p - IND * 3.0, p + IND * 6.0, 7.5, 32, 0.3))
    fondi(o, terna_porta(T.SPINA_F40, AV).lastra(tondo(7.1, 5.1, 1.2, 3), -8.0, 0, 0.3))
    meno(o, [asta(p - IND * 0.1, p + IND * 12.0, 5.6, 32, 0)])
    lente = ritaglio(Dietro, fuori, 6.6, 8.0)
    if variante != "buono":
        meno(lente, [scatola(1100.0, 1172.0, M + 20.0, M + 38.0, 2600.0, 2800.0, 0)])
    return finito(ID, [(o, "scatola", ((0.10, 0.10, 0.11), 0.0, 0.6)), (lente, "lente", trasparente("lente", (0.7, 0.02, 0.02), 0.6))])

if __name__ == "__main__":
    genera(ID, crea)
