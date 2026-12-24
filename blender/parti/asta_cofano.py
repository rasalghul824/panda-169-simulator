"""Asta che regge il cofano aperto. In sede, sdraiata lungo la longherina destra; il gioco la alza."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from carrozzeria import A_PERNO, DX, L_ASTA, PLASTICA_NERA, QA, RIPOSO, ZINCATO, asta, finito, fondi, genera, morbida, tubo  # noqa: E402

ID = "asta_cofano"


def crea(variante="nuova"):
    r = QA["diametro"] / 2
    corpo = tubo(morbida([A_PERNO + DX * 17.0, A_PERNO, A_PERNO + RIPOSO * (L_ASTA + 9.0)], 5.0, 1.5), r, 20)
    collare = A_PERNO + RIPOSO * (L_ASTA - 9.5)         # il cofano si appoggia qui
    fondi(corpo, asta(collare, collare + RIPOSO * 3.0, r + 6.0, 24, 0.4))
    return finito(ID, [(corpo, "acciaio", ZINCATO)])


if __name__ == "__main__":
    genera(ID, crea)
