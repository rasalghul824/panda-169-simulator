"""Maniglione del portellone: guscio fuori, due appoggi per le viti da dentro, posti delle luci targa, pulsante I33 sotto. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import portellone_comune as T  # noqa: E402
from porte import A, AV, Dietro, IND, M, TINTA, box, filettato, finito, fondi, genera, meno, scatola  # noqa: E402
from auto import asta  # noqa: E402
from elettrico import terna_porta, tondo  # noqa: E402

ID = "maniglia_portellone"


def crea(variante="buona"):
    s0, s1, m, z1 = T.MANIGLIA_P
    s = 2.5
    dentro = lambda: Dietro.lastra(-0.4, 90.0, box(-300.0, 700.0, 300.0, 830.0))  # noqa: E731
    o = scatola(s0, s1, M - m, M + m, 2760.0, z1, 6.0)
    meno(o, [scatola(s0 + s, s1 - s, M - m + s, M + m - s, 2740.0, z1 - s, 4.0)])
    viti = [(T.vite_maniglia(su, d), AV, "vite_portellone") for su, d in T.VITI_MAN]
    for p, _, _ in viti:                            # appoggi pieni, dal guscio alla lamiera
        a = asta(p + IND * 0.5, A(-p.x, p.y, z1 - 1.0), 7.0, 32, 0.1)
        fondi(o, a)
    meno(o, [dentro(), *[filettato(*v) for v in viti]])
    l0, l1, d, z0, zl = T.LUCE_T
    meno(o, [scatola(s0 - 5.0, l1 + 0.4, M + k * d - 35.6, M + k * d + 35.6, 2700.0, zl + 0.3, 0) for k in (-1, 1)])
    b0, b1 = T.PULSANTE
    meno(o, [scatola(s0 - 5.0, s0 + 5.0, M + b0 + 1.0, M + b1 - 1.0, 2813.0, 2829.0, 0)])
    corpo = scatola(s0 + s + 0.05, 767.0, M + b0, M + b1, 2812.0, 2830.0, 0.6)
    fondi(corpo, terna_porta(T.SPINA_MAN, AV).lastra(tondo(7.1, 5.1, 1.2, 3), -18.0, 0, 0.3))
    rotta = variante != "buona"
    tasto = scatola(s0 - 1.2, s0 + s, M + b0 + 1.4, M + b1 - 1.4, 2813.4, 2828.6, 0.6)
    if rotta:
        meno(tasto, [scatola(s0 - 5.0, s0 + 9.0, M + 40.0, M + 42.5, 2810.0, 2824.0, 0)])
    return finito(ID, [(o, "carrozzeria", TINTA), (corpo, "interruttore", ((0.08, 0.08, 0.09), 0.0, 0.6)), (tasto, "pulsante", ((0.03, 0.03, 0.032), 0.0, 0.9))], 40)

if __name__ == "__main__":
    genera(ID, crea)
