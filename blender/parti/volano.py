"""Volano con corona dentata. Assi del motore."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, FACCIA_VOLANO, GHISA, LAVORATO, P, Polygon, SX, VITI_VOLANO, cil, dipingi, fetta, giro, meno, passante, pezzo, sottrai  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "volano"


def crea(variante="nuovo"):
    q = quote(ID)
    n, rc, f = int(q["denti"]), q["diametro_corona"] / 2, -FACCIA_VOLANO
    s, rf = q["spessore"], q["diametro_frizione"] / 2
    disco = giro([(0, f), (113, f), (113, f + 12), (110, f + s), (rf + 2, f + s), (rf + 1, f + s - 0.8), (62, f + s - 0.8), (60, f + 11), (40, f + 9), (0, f + 9)], (0, 0, 0), SX, 128)
    meno(disco, [cil((0, 0, 0), SX, f - 5, f + 40, 10.05, 48, 0.1)] + [passante(P(a, FACCIA_VOLANO - 9, c), SX, 5.1, -20, 30) for a, c in VITI_VOLANO])
    meno(disco, [cil(P(105 * math.cos(math.radians(a)), 0, 105 * math.sin(math.radians(a))), SX, f + 8, f + 40, 3.4, 24, 0.1) for a in range(20, 380, 60)])
    passo = 2 * math.pi / n
    denti = []
    for k in range(n):
        for d, r in ((-0.30, rc - 5), (-0.15, rc), (0.15, rc), (0.30, rc - 5)):
            denti.append((r * math.cos(passo * (k + d)), r * math.sin(passo * (k + d))))
    corona = fetta(Polygon(denti), -f - 6 - q["larghezza_corona"], -f - 6, 0)
    sottrai(corona, cil((0, 0, 0), SX, f - 5, f + 40, 113.05, 128, 0.1))
    faccia = lambda c, nn: nn[1] < -0.9 and 62 < math.hypot(c[0], c[2]) < rf  # noqa: E731
    dipingi(disco, "ghisa", GHISA, ("faccia", LAVORATO if variante == "nuovo" else ((0.12, 0.13, 0.24), 0.9, 0.35), faccia))
    return pezzo(ID, [(disco,), (corona, "corona", ACCIAIO_SCURO)])


if __name__ == "__main__":
    genera(ID, crea)
