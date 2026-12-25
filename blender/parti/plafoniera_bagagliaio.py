"""Luce del bagagliaio (G40), sul fianco sinistro: scatola con la presa sotto, lente verso il centro. In sede. Sagoma e posto ipotizzati."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import G40, GRIGIO, OSSIDO, finito, genera, presa, quote, tondo, trasparente  # noqa: E402
from interni import fondi, meno  # noqa: E402

ID = "plafoniera_bagagliaio"


def crea(variante="buona"):
    q = quote(ID)
    a, b, p = q["altezza"] / 2, q["larghezza"] / 2, q["profondita"]
    o = G40.lastra(tondo(a, b, 4.0, 4), 0, p - 2.2, 0.4)
    meno(o, [G40.lastra(tondo(a - 1.8, b - 1.8, 2.5, 4), 1.8, p, 0.2)])
    fondi(o, G40.box(-6.0, 6.0, -b + 1.0, -22.1, 1.0, 14.5, 0.3))        # portalampada
    fondi(o, presa("G40", 3.0))
    lente = G40.lastra(tondo(a, b, 4.0, 4), p - 2.1, p, 0.5)
    buona = variante == "buona"
    return finito(ID, [(o, "corpo", GRIGIO if buona else OSSIDO), (lente, "lente", trasparente("lente", (0.92, 0.92, 0.90) if buona else (0.65, 0.6, 0.4), 0.45 if buona else 0.8))])


if __name__ == "__main__":
    genera(ID, crea)
