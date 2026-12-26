"""Centralina dell'airbag (M60): sul tunnel, tre orecchie e due spine davanti. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import GRIGIO, M60, DADI_M60, V, SU, finito, fondi, genera, presa, quote, sottrai, unisci  # noqa: E402
from auto import asta, piastra  # noqa: E402

ID = "centralina_airbag"


def scatola(s0, s1, y0, y1, z0, z1, k=0.8):
    return piastra([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], (-s1, 0, 0), (0, 1, 0), (0, 0, 1), s1 - s0, k)


def crea(variante="buona"):
    q = quote(ID)
    s, z0, z1, y0, y1 = M60
    base = scatola(s, s + 3.0, y0 - 1.0, y1 + 1.0, z0 + 2.0, z1 - 1.0, 0.4)
    for z, y in DADI_M60[: 3 if variante == "buona" else 2]:
        fuori = y < y0
        fondi(base, scatola(s, s + 3.0, *((y - 8.0, y0 + 6.0) if fuori else (y1 - 6.0, y + 8.0)), z - 9.0, z + 9.0, 0.4))
        sottrai(base, asta((-s - 9.0, y, z), (-s + 9.0, y, z), 3.4, 28, 0))
    fondi(base, scatola(s + 2.5, s + q["altezza"], y0, y1, z0 + 8.4, z1 - 1.5, 2.0))
    freccia = piastra([(-714.0, z0 + 40.0), (-699.0, z0 + 20.0), (-684.0, z0 + 40.0), (-694.0, z0 + 40.0), (-694.0, z0 + 66.0), (-704.0, z0 + 66.0), (-704.0, z0 + 40.0)], (-(s + q["altezza"] + 0.5), 0, 0), (0, 1, 0), (0, 0, 1), 0.46, 0)
    prese = unisci([presa(p, 8.3) for p in ("M60 A", "M60 B")], "prese")
    return finito(ID, [(base, "cassa", ((0.55, 0.55, 0.56), 0.9, 0.5)), (freccia, "freccia", ((0.85, 0.84, 0.80), 0.0, 0.6)), (prese, "prese", ((0.80, 0.62, 0.05), 0.0, 0.5))])


if __name__ == "__main__":
    genera(ID, crea)
