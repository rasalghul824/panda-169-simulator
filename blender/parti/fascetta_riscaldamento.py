"""Fascetta a orecchio dei manicotti del riscaldamento. Asse del foro lungo Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import ACCIAIO, DX, asta, finito, fondi, genera, giro, meno, quote  # noqa: E402

ID = "fascetta_riscaldamento"


def crea(variante="nuova"):
    q = quote(ID)
    r, m = q["diametro"] / 2 + 0.03, q["larghezza"] / 2
    corpo = giro([(r, -m), (r + 0.9, -m), (r + 0.9, m), (r, m)], (0, 0, 0), DX, 64)
    # L'orecchio: si schiaccia con la pinza e stringe il nastro.
    fondi(corpo, asta((0, -m + 0.4, r + 2.2), (0, m - 0.4, r + 2.2), 3.0, 24, 0.3))
    meno(corpo, [asta((0, -m - 5, r + 2.2), (0, m + 5, r + 2.2), 1.6, 24, 0.1), asta((0, -m - 5, 0), (0, m + 5, 0), r, 64, 0.0001)])
    return finito(ID, [(corpo, "acciaio", ACCIAIO)])


if __name__ == "__main__":
    genera(ID, crea)
