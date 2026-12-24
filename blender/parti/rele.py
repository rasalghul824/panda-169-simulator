"""Relè a cinque lame. +Y = fuori dalla sede, y=0 = piano della centralina."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import ACCIAIO, GRIGIO, Terna, V, finito, genera, quote, tondo, unisci  # noqa: E402

ID = "rele"


def crea(variante="buono"):
    q = quote(ID)
    a, s, h = q["spessore"] / 2, q["larghezza"] / 2, q["altezza"]
    t = Terna((0, 0, 0), V((1, 0, 0)), V((0, 0, -1)))      # w = +Y
    base = t.lastra(tondo(a, s, 1.2, 3), 0.1, 4, 0.3)
    cappa = t.lastra(tondo(a - 0.4, s - 0.4, 1.2, 3), 4.05, h, 0.6)
    lame = [t.box(u - 0.4, u + 0.4, -3.1, 3.1, -9, 0.05, 0.1) for u in (-6, 6)]
    colpito = variante != "buono"
    voci = [(base, "base", GRIGIO), (cappa, "cappa", ((0.03, 0.03, 0.035), 0, 0.45) if not colpito else ((0.13, 0.08, 0.04), 0, 0.8)), (unisci(lame, "lame"), "lame", ACCIAIO)]
    return finito(ID, voci)


if __name__ == "__main__":
    genera(ID, crea)
