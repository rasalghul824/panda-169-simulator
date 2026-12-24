"""Fusibile a lama mini. +Y = fuori dalla sede, y=0 = piano della centralina. Il gioco colora il corpo secondo gli ampere."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import ACCIAIO, BRUCIATO, Terna, V, finito, genera, quote, sottrai, tubo, unisci  # noqa: E402

ID = "fusibile"


def crea(variante="buono"):
    q = quote(ID)
    a, s, h = q["larghezza"] / 2, q["spessore"] / 2, q["altezza"]
    t = Terna((0, 0, 0), V((1, 0, 0)), V((0, 0, -1)))      # w = +Y
    sopra = 8.3
    corpo = t.lastra([(-a, -s), (a, -s), (a, s), (-a, s)], 0.1, sopra, 0.4)
    for u in (-4.05, 4.05):
        sottrai(corpo, t.box(u - 1.45, u + 1.45, -0.45, 0.45, -5, sopra - 1, 0))
    sottrai(corpo, t.box(-2.5, 2.5, -5, 5, 1.5, sopra - 1.6, 0))
    lame = [t.box(u - 1.4, u + 1.4, -0.4, 0.4, sopra - h, sopra - 1.1, 0.1) for u in (-4.05, 4.05)]
    rotto = variante != "buono"
    ponte = [(-2.7, 4.6), (-1.2, 5.4), (0.0, 4.2)] if rotto else [(-2.7, 4.6), (-1.2, 5.6), (1.2, 3.6), (2.7, 4.6)]
    filo = tubo([t.p(u, 0, w) for u, w in ponte], 0.25, 8)
    voci = [(corpo, "corpo", ((0.75, 0.68, 0.05), 0, 0.3)), (unisci(lame, "lame"), "lame", ACCIAIO), (filo, "filo", ACCIAIO if not rotto else BRUCIATO)]
    return finito(ID, voci)


if __name__ == "__main__":
    genera(ID, crea)
