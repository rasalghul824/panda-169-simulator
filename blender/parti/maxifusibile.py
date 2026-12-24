"""Fusibile maxi. +Y = fuori dalla sede, y=0 = piano della centralina. Il gioco colora il corpo secondo gli ampere."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import ACCIAIO, BRUCIATO, Terna, V, finito, genera, quote, sottrai, unisci  # noqa: E402

ID = "maxifusibile"


def crea(variante="buono"):
    q = quote(ID)
    a, s, h = q["larghezza"] / 2, q["spessore"] / 2, q["altezza"]
    t = Terna((0, 0, 0), V((1, 0, 0)), V((0, 0, -1)))      # w = +Y
    sopra = 20.0
    corpo = t.lastra([(-a, -s), (a, -s), (a, s), (-a, s)], 0.1, sopra, 0.8)
    for u in (-10.2, 10.2):
        sottrai(corpo, t.box(u - 4.1, u + 4.1, -0.7, 0.7, -5, sopra - 3, 0))
    sottrai(corpo, t.box(-6, 6, -9, 9, 4, sopra - 4, 0))
    lame = [t.box(u - 4, u + 4, -0.4, 0.4, sopra - h, sopra - 3.1, 0.1) for u in (-10.2, 10.2)]
    rotto = variante != "buono"
    ponte = t.lastra([(-5.9, -0.4), (-1.5 if rotto else 5.9, -0.4), (-1.5 if rotto else 5.9, 0.4), (-5.9, 0.4)], 9, 11.5, 0.05)
    voci = [(corpo, "corpo", ((0.75, 0.35, 0.03), 0, 0.3)), (unisci(lame, "lame"), "lame", ACCIAIO), (ponte, "ponte", ACCIAIO if not rotto else BRUCIATO)]
    return finito(ID, voci)


if __name__ == "__main__":
    genera(ID, crea)
