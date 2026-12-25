"""Freccia laterale destra (F21) sul parafango: lente, corpo e portalampada con la presa. In sede; la sinistra (F20) la specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import F21, GRIGIO, OSSIDO, finito, fondi, genera, presa, quote, sottrai, tondo, trasparente  # noqa: E402

ID = "freccia_laterale"
FUORI = 5.0                                         # quanto sporge dalla lamiera


def crea(variante="nuova"):
    q, t = quote(ID), F21                 # u = indietro, v = su, w = verso il motore; w = 0 sulla lamiera
    a, h, n = q["larghezza"] / 2, q["altezza"] / 2, q["profondita"] - FUORI
    lente = t.lastra(tondo(a, h, 9), -FUORI, -0.45, 1.2)
    sottrai(lente, t.lastra(tondo(a - 9, h - 7, 5), -FUORI + 1.6, 5, 0.2))
    corpo = t.lastra(tondo(a - 6.5, h - 4, 7), -0.4, n, 0.3)
    sottrai(corpo, t.lastra(tondo(a - 8.5, h - 6, 5), -3, n - 2.0, 0.2))
    fondi(corpo, t.cil((0, 0, n - 1.9), (0, 0, 32), 9.0, 40, 0.6))
    fondi(corpo, presa("F21", 5.0))
    sottrai(corpo, t.cil((0, 0, n - 6), (0, 0, 25.2), 5.6, 40, 0))
    ossido = variante != "nuova"
    return finito(ID, [(lente, "lente", trasparente("lente", (0.95, 0.75, 0.5) if not ossido else (0.6, 0.55, 0.35), 0.45 if not ossido else 0.85)), (corpo, "corpo", GRIGIO if not ossido else OSSIDO)])

if __name__ == "__main__":
    genera(ID, crea)
