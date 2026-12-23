"""Stantuffo in alluminio con spinotto. Origine al centro dello spinotto, cielo verso l'alto."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import DX, GOLE, LAVORATO, SU, cil, dipingi, fondi, giro, meno, pezzo, scatola  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "pistone"


def crea(variante="nuovo"):
    q = quote(ID)
    r, c, giu = q["diametro"] / 2, q["altezza_compressione"], q["altezza_compressione"] - q["altezza"]
    p = [(0, c - q["profondita_camera"]), (29.4, c - q["profondita_camera"]), (30.6, c), (r - 0.9, c), (r - 0.4, c - 0.5)]
    for inizio, h in zip(GOLE, (q["gola_1"], q["gola_2"], q["gola_3"])):
        p += [(r - 0.4, c - inizio), (32.1, c - inizio), (32.1, c - inizio - h - 0.04), (r - 0.4, c - inizio - h - 0.04)]
    p += [(r - 0.4, 9.5), (r, 8.5), (r, giu + 0.6), (r - 0.6, giu), (31.5, giu), (30.5, 4), (26, 13), (18, 18), (0, 19)]
    o = giro(p, (0, 0, 0), SU, 96)
    for s in (-1, 1):
        portata = cil((0, 0, 0), DX * s, 11.5, 31.5, 13, 48, 0.8)
        fondi(portata, scatola(0, 22, *sorted((s * 12, s * 31)), -8, 8, 0.5))
        fondi(o, portata)
    rs = q["diametro_spinotto"] / 2
    meno(o, [cil((0, 0, 0), DX, -50, 50, rs + 0.01, 64, 0.1)] + [scatola(giu - 5, -14.5, *sorted((s * 27, s * 45)), -15, 15, 0) for s in (-1, 1)])
    spinotto = giro([(5.5, -26.5), (rs - 0.6, -26.5), (rs, -25.9), (rs, 25.9), (rs - 0.6, 26.5), (5.5, 26.5)], (0, 0, 0), DX, 64)
    vecchio = variante != "nuovo"
    mantello = lambda c_, n: c_[0] < 9 and abs(n[0]) < 0.3 and math.hypot(c_[1], c_[2]) > r - 0.2 and abs(c_[2]) > 18  # noqa: E731
    cielo = lambda c_, n: c_[0] > c - 3 and n[0] > 0.3  # noqa: E731
    dipingi(o, "alluminio", ((0.62, 0.62, 0.63), 1.0, 0.35), ("cielo", ((0.10, 0.08, 0.065), 0.2, 0.85) if vecchio else ((0.45, 0.44, 0.43), 0.9, 0.5), cielo),
            ("mantello", ((0.20, 0.17, 0.15), 0.8, 0.85) if vecchio else ((0.16, 0.16, 0.17), 0.3, 0.6), mantello))
    return pezzo(ID, [(o,), (spinotto, "spinotto", LAVORATO)])


if __name__ == "__main__":
    genera(ID, crea)
