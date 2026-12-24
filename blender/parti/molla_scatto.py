"""Molla dello scatto, montata: capo in y=0 contro il grano, spire verso -Y fino alla sfera."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import ACCIAIO_SCURO, Vector, math, pezzo, quote, genera  # noqa: E402
from auto import tubo  # noqa: E402

ID = "molla_scatto"


def crea(variante="nuova"):
    q = quote(ID)
    f, n = q["diametro_filo"] / 2, q["spire"]
    r, lunga = q["diametro_esterno"] / 2 - f, q["lunghezza"] - 2 * f
    # Prima e ultima spira chiuse, le altre a passo uguale.
    def linea(t0, t1):
        out = []
        passi = int((t1 - t0) * 20)
        for i in range(passi + 1):
            t = t0 + (t1 - t0) * i / passi
            chiusa = 2.1 * f * 2 / 2
            y = t * chiusa if t < 1 else lunga - (n - t) * chiusa if t > n - 1 else chiusa + (t - 1) * (lunga - 2 * chiusa) / (n - 2)
            out.append(Vector((r * math.cos(2 * math.pi * t), -f - y, r * math.sin(2 * math.pi * t))))
        return out
    pezzi = [tubo(linea(0, n), f, 8)] if variante == "nuova" else [tubo(linea(0, n * 0.55), f, 8)]
    return pezzo(ID, [(pezzi[0], "acciaio", ACCIAIO_SCURO)])


if __name__ == "__main__":
    genera(ID, crea)
