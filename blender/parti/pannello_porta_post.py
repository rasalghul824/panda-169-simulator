"""Pannello interno della porta posteriore destra, col bracciolo. In sede; il sinistro lo specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import DX, DZ_ALZA, DZ_SERRATURA, MANIGLIA_INT, PANNELLO, SU_TAMBURO, Z_TAMBURO, affinity, DZ, griglia, faccia_dado, foro, Fianco, PORTA, PORTE, box, finito, fondi, genera, meno, quote, ritaglio, tondo  # noqa: E402
from interni import RIVESTIMENTO  # noqa: E402

ID = "pannello_porta_post"


def crea(variante="buono"):
    s = quote(ID)["spessore"]
    c = PORTE["post"].buffer(-44.0)
    z0, _, z1, _ = c.bounds
    c = tondo(c.intersection(box(z0 + 45.0, 78.0, z1 - 4.0, 782.0)), 18.0)
    z0, _, z1, _ = c.bounds
    # Il bordo si ferma a mezzo millimetro dalla porta: lo tengono le clip, che non sono modellate. Dentro il bordo stanno i dadi dell'alzacristallo.
    o = ritaglio(Fianco, c, PORTA + 0.4, PANNELLO + s)
    meno(o, [ritaglio(Fianco, c.buffer(-3.0), PORTA - 9, PANNELLO)])
    manico = affinity.translate(MANIGLIA_INT, DZ_SERRATURA)
    meno(o, [ritaglio(Fianco, manico.buffer(0.5), PORTA - 9, PORTA + 40)])
    meno(o, [foro(faccia_dado(SU_TAMBURO, Z_TAMBURO + DZ_ALZA), DX, 8.0, 30)])        # perno della manovella
    if variante != "buono":
        meno(o, [ritaglio(Fianco, box(z0 - 9, 60.0, z0 + 34.0, 128.0), PORTA - 9, PORTA + 30)])
    meno(o, griglia(DZ))                         # fessure davanti all'altoparlante
    b = tondo(box(z0 + (z1 - z0) * 0.3, 540.0, z0 + (z1 - z0) * 0.86, 596.0), 14.0)
    fondi(o, ritaglio(Fianco, b, PANNELLO + s - 0.3, PORTA + 46.0))
    t = tondo(box(z0 + (z1 - z0) * 0.48, 112.0, z0 + (z1 - z0) * 0.7, 250.0).intersection(c.buffer(-8)), 16.0)
    if not t.is_empty:                              # tasca
        tasca = ritaglio(Fianco, t, PANNELLO + s - 0.3, PORTA + 34.0)
        meno(tasca, [ritaglio(Fianco, box(t.bounds[0] + 3, t.bounds[1] + 3, t.bounds[2] - 3, 290.0), PANNELLO + s, PORTA + 31.0)])
        fondi(o, tasca)
    return finito(ID, [(o, "plastica", RIVESTIMENTO)], 40)


if __name__ == "__main__":
    genera(ID, crea)
