"""Anello elastico in punta alla semiasse, aperto dietro il planetario. Origine al centro, asse Y."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import ACCIAIO_SCURO, Vector, math, pezzo, quote, genera  # noqa: E402
from auto import tubo  # noqa: E402

ID = "anello_semiasse"


def crea(variante="nuovo"):
    q = quote(ID)
    f = q["diametro_filo"] / 2
    r = q["diametro_esterno"] / 2 - f
    a = math.asin(q["apertura"] / 2 / r)
    p = []
    for k in range(65):
        t = a + (2 * math.pi - 2 * a) * k / 64
        storto = 0.0 if variante == "nuovo" else max(0.0, k / 64 - 0.6)
        p.append(Vector((r * math.cos(t) * (1 - 0.4 * storto), 9 * storto ** 1.5, r * math.sin(t) * (1 - 0.4 * storto))))
    return pezzo(ID, [(tubo(p, f, 12), "acciaio", ACCIAIO_SCURO if variante == "nuovo" else ((0.33, 0.24, 0.16), 1.0, 0.6))])


if __name__ == "__main__":
    genera(ID, crea)
