"""Lampada C5W a siluro. Origine al centro, lunga lungo Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import math  # noqa: E402

from comune import tornito  # noqa: E402
from elettrico import ZINCO, finito, trasparente  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "lampada_c5w"


def crea(variante="nuova"):
    q = quote(ID)
    r, n = q["diametro"] / 2, q["lunghezza"] / 2
    capi = []
    for v in (-1, 1):
        p = [(0, n), (1.6, n), (4.25, n - 3.0), (4.25, n - 7.0), (0, n - 7.0)]
        capi.append(tornito("capo", [(x, v * z) for x, z in p][::v], 32))
    arco = [(r - 1.6 + 1.6 * math.sin(math.radians(k)), n - 8.65 + 1.6 * math.cos(math.radians(k))) for k in range(0, 91, 15)]
    vetro = tornito("vetro", [(0, n - 7.05), *arco, *[(x, -z) for x, z in arco[::-1]], (0, -n + 7.05)], 40)
    buona = variante == "nuova"
    return finito(ID, [(capi[0], "capo_a", ZINCO), (capi[1], "capo_b", ZINCO), (vetro, "vetro", trasparente("vetro", (0.9, 0.92, 0.95) if buona else (0.05, 0.04, 0.04), 0.35 if buona else 0.95))])

if __name__ == "__main__":
    genera(ID, crea)
