"""Maniglia esterna, uguale sulle due porte. In sede sulla porta davanti destra."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import A, asta, pelle, Fianco, PLASTICA_NERA, box, finito, fondi, genera, meno, ritaglio, tondo  # noqa: E402

ID = "maniglia_porta"


def crea(variante="buona"):
    piastra_ = ritaglio(Fianco, tondo(box(1130.0, 690.0, 1290.0, 742.0), 14.0), -3.0, -0.2)
    leva = ritaglio(Fianco, tondo(box(1136.0, 716.0, 1284.0, 738.0), 9.0), -26.0, -2.7)
    meno(leva, [ritaglio(Fianco, box(1152.0, 700.0, 1268.0, 750.0), -17.0, -2.9)])        # posto per le dita
    if variante != "buona":
        meno(leva, [ritaglio(Fianco, box(1200.0, 700.0, 1212.0, 750.0), -40.0, -2.9)])
        meno(leva, [ritaglio(Fianco, box(1200.0, 700.0, 1300.0, 750.0), -40.0, -1.0)])
    fondi(piastra_, leva)
    # Dal lato della cerniera nascosta esce il dente che spinge l'asta della serratura.
    y = pelle(1275.0, 727.0)
    fondi(piastra_, asta(A(727.0, y - 14.0, 1275.0), A(727.0, y + 5.0, 1275.0), 4.0, 24, 0.4))
    return finito(ID, [(piastra_, "plastica", PLASTICA_NERA)], 40)


if __name__ == "__main__":
    genera(ID, crea)
