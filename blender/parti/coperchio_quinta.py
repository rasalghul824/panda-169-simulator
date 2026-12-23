"""Coperchio in lamiera sopra la quinta. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import COPERCHIO, FONDO_SCATOLA, L, LAMIERA, P, SX, VITI_COPERCHIO, fondi, genera, meno, passante, pezzo, quote  # noqa: E402

ID = "coperchio_quinta"


def crea(variante="nuovo"):
    q = quote(ID)
    t, f = q["spessore_lamiera"], FONDO_SCATOLA
    o = L(COPERCHIO.buffer(t), f + 0.02, f + q["profondita"], 3.0)
    fondi(o, L(COPERCHIO.buffer(15.5), f, f + t, 0.3))
    meno(o, [L(COPERCHIO, f - 10, f + q["profondita"] - t, 1.5)] + [passante(P(u, -f - t, z), SX, 3.3, -10, 10) for u, z in VITI_COPERCHIO])
    if variante != "nuovo":
        for v in o.data.vertices:   # bordo tirato giu' da una vite stretta troppo
            u, z, s = -v.co.x * 1000, -v.co.y * 1000, -v.co.z * 1000
            d = ((u - VITI_COPERCHIO[2][0]) ** 2 + (z - VITI_COPERCHIO[2][1]) ** 2) ** 0.5
            if s < f + t + 1 and d < 22 and not COPERCHIO.buffer(t + 1).contains(__import__("shapely").Point(u, z)):
                v.co.z -= 0.0022 * (1 - d / 22)
    return pezzo(ID, [(o, "lamiera", LAMIERA if variante == "nuovo" else ((0.12, 0.08, 0.05), 0.5, 0.7))])


if __name__ == "__main__":
    genera(ID, crea)
