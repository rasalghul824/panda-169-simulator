"""Paracalore: lamiera curva davanti al catalizzatore, due viti. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scarico import BORCHIE, CATALIZZATORE, MOTORE, P, SU, U_BORCHIE, asta, finito, genera, math, meno, piastra, quote  # noqa: E402

ID = "paracalore_scarico"
APERTURA = 84                               # gradi per parte, dal davanti


def crea(variante="nuovo"):
    q = quote(ID)
    r, s, h = q["raggio"], q["spessore"], q["altezza"]
    a = [math.radians(-APERTURA + 2 * APERTURA * k / 56) for k in range(57)]
    c = MOTORE + P(U_BORCHIE, CATALIZZATORE.y, CATALIZZATORE.z)
    contorno = [(-math.cos(t) * k, math.sin(t) * k) for k, giro in ((r + s, a), (r, a[::-1])) for t in giro]
    o = piastra(contorno, c - SU * (h / 2), (0, 0, 1), (0, 1, 0), h, 0.15)   # indietro x destra = alto
    fori = [asta(c + v * (r - 8), c + v * (r + 9), q["diametro_fori"] / 2, 32, 0.1) for v in BORCHIE]
    if variante != "nuovo":
        v = BORCHIE[1]
        fori.append(piastra([(-0.7, 2), (0.9, 2), (0.6, 22), (3, 40), (2.2, 40), (-0.8, 22)], c + v * (r - 8), SU, v.cross(SU), 16, 0))
    meno(o, fori)
    return finito(ID, [(o, "alluminio", ((0.72, 0.72, 0.72), 1.0, 0.35) if variante == "nuovo" else ((0.42, 0.37, 0.32), 0.8, 0.6))])


if __name__ == "__main__":
    genera(ID, crea)
