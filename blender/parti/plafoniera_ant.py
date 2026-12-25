"""Plafoniera davanti (G10): corpo nell'apertura del cielo, cornice sotto, lente a bilanciere che fa da interruttore. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import G10, GRIGIO, finito, genera, presa, quote, tondo, trasparente  # noqa: E402
from interni import fondi, meno  # noqa: E402

ID = "plafoniera_ant"


def crea(variante="buona"):
    q = quote(ID)
    a, b = q["larghezza"] / 2, q["profondita"] / 2
    fondo, bordo = 1.8, 3.6                         # cornice, sotto il cielo
    cima = bordo + 9.0 - q["altezza"]
    o = G10.lastra(tondo(a, b, 6.0, 5), fondo, bordo, 0.4)
    fondi(o, G10.box(-42.0, 42.0, -25.0, 25.0, cima, fondo + 0.4, 1.0))
    meno(o, [G10.box(-40.0, 40.0, -23.0, 23.0, cima + 1.8, bordo + 5.0, 0.5)])
    fondi(o, presa("G10", 3.0))
    lente = G10.lastra(tondo(39.6, 22.6, 4.0, 5), 4.0, bordo + 9.0, 2.0)
    meno(lente, [G10.lastra(tondo(38.0, 21.0, 3.0, 5), 0.0, bordo + 7.4, 1.0)])
    if variante != "buona":                         # lente ingiallita e crepata
        meno(lente, [G10.box(12.0, 13.2, -30.0, 6.0, 0.0, 30.0, 0)])
    return finito(ID, [(o, "corpo", GRIGIO), (lente, "lente", trasparente("lente", (0.92, 0.92, 0.90) if variante == "buona" else (0.75, 0.65, 0.35), 0.45))])


if __name__ == "__main__":
    genera(ID, crea)
