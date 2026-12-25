"""Maniglia interna: vaschetta incassata nel pannello e leva che tira il cavo della serratura. In sede sulla porta davanti destra."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import A, Fianco, MANIGLIA_INT, PANNELLO, PLASTICA_NERA, asta, box, finito, fondi, genera, meno, nella_porta, quote, ritaglio, tondo  # noqa: E402

ID = "maniglia_interna"
ARGENTO = ((0.42, 0.43, 0.45), 0.3, 0.4)


def crea(variante="buona"):
    q = quote(ID)
    f = PANNELLO + quote("pannello_porta_ant")["spessore"]          # faccia del pannello che si vede
    fuori, dentro = tondo(MANIGLIA_INT.buffer(-0.3), 6.0), tondo(MANIGLIA_INT.buffer(-2.8), 5.0)
    o = ritaglio(Fianco, fuori, f - q["profondita"], f + 2.4)
    fondi(o, ritaglio(Fianco, tondo(MANIGLIA_INT.buffer(5.0), 10.0), f + 0.05, f + 2.5))
    meno(o, [ritaglio(Fianco, dentro, f - q["profondita"] + 2.0, f + 30.0)])
    z = 1054.0
    y = nella_porta(630.0, z) - (f - 50.0) + 3.0
    fondi(o, asta(A(609.0, y, z), A(651.0, y, z), 1.8, 20, 0.1))
    leva = ritaglio(Fianco, tondo(box(992.0 if variante == "buona" else 1030.0, 615.0, 1059.0, 645.0), 4.0), f - 5.5, f - 0.5)
    fondi(leva, asta(A(615.5, y, z), A(644.5, y, z), 4.2, 24, 0.2))
    meno(leva, [asta(A(600.0, y, z), A(660.0, y, z), 2.0, 20, 0)])
    return finito(ID, [(o, "vaschetta", PLASTICA_NERA), (leva, "leva", ARGENTO)], 40)


if __name__ == "__main__":
    genera(ID, crea)
