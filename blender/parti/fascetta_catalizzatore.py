"""Collare tra catalizzatore e tubo centrale: la gola a V tira insieme i due labbri. Origine tra i labbri, asse del tubo lungo z; orecchie verso +y, bullone lungo x."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scarico import BORDO_LABBRO, CONO_LABBRO, NASTRO, QC, QU, R_LABBRO, VISSUTO, collare, finito, genera  # noqa: E402
from minuteria import ZINCO  # noqa: E402

ID = "fascetta_catalizzatore"


def crea(variante="nuova"):
    R = R_LABBRO
    gola = lambda r: QU["spessore"] / 2 + 0.05 + BORDO_LABBRO + CONO_LABBRO * (R - r) + 0.12  # noqa: E731
    fondo = R - 3.0
    meta = [(R + 0.25, gola(R)), (fondo, gola(fondo)), (fondo, gola(fondo) + 2.4), (R + NASTRO, gola(R) + 2.0)]
    profilo = [(a, -z) for a, z in meta[::-1]] + meta
    nastro, bullone = collare(QC, profilo)
    colore = ZINCO if variante == "nuova" else VISSUTO
    return finito(ID, [(bullone, "staffa", colore), (nastro, "sella", colore)])


if __name__ == "__main__":
    genera(ID, crea)
