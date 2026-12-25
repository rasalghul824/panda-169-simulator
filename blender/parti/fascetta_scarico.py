"""Collare tra tubo centrale e silenziatore: stringe il capo tagliato. Origine sull'asse del tubo, che corre lungo z; orecchie verso +y, bullone lungo x."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scarico import NASTRO, QF, VISSUTO, collare, finito, genera  # noqa: E402
from minuteria import ZINCO  # noqa: E402

ID = "fascetta_scarico"


def crea(variante="nuova"):
    r, h = QF["diametro"] / 2 - 0.42, QF["larghezza"] / 2
    profilo = [(r, -h), (r, h), (r + NASTRO, h), (r + NASTRO, -h)]
    nastro, bullone = collare(QF, profilo)
    colore = ZINCO if variante == "nuova" else VISSUTO
    return finito(ID, [(bullone, "staffa", colore), (nastro, "sella", colore)])


if __name__ == "__main__":
    genera(ID, crea)
