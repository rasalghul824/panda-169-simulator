"""Porta posteriore destra, nuda: senza vetro, pannello e serratura. In sede; la sinistra la specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import TINTA, finito, genera, porta  # noqa: E402

ID = "porta_post"


def crea(variante="buona"):
    o = porta("post")
    if variante != "buona":                         # marcia in basso, dove i fori di scolo si tappano
        from porte import A, DX, asta, meno, pelle
        z0 = 1500.0
        meno(o, [asta(A(44.0 + 7 * (k % 2), 40.0, z0 + 15.3 * k), A(44.0 + 7 * (k % 2), 150.0, z0 + 15.3 * k), 12.0 - 1.5 * abs(k - 3), 14 + k, 0.1) for k in range(7)])
    return finito(ID, [(o, "carrozzeria", TINTA)], 40)


if __name__ == "__main__":
    genera(ID, crea)
