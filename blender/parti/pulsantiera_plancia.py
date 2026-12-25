"""Mostrina dei pulsanti al centro della plancia (H90): qui c'e' il fendinebbia davanti. In sede, guarda chi guida."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import GRIGIO, H90, PLASTICA, finito, fondi, genera, meno, presa, quote, tondo, unisci  # noqa: E402

ID = "pulsantiera_plancia"


def crea(variante="buona"):
    q, t = quote(ID), H90                 # w = verso chi guida, w=0 = faccia della plancia
    a, c, n = q["larghezza"] / 2, q["altezza"] / 2, int(q["pulsanti"])
    corpo = t.lastra(tondo(a, c, 3), -20.5, 3.5, 0.8)
    fondi(corpo, t.lastra(tondo(a + 3, c + 2.5, 4), 0.15, 2.5, 0.6))
    fondi(corpo, presa("H90", 9.0))
    passo = (2 * a - 6) / n
    posti = [-a + 3 + passo * (k + 0.5) for k in range(n)]
    meno(corpo, [t.box(u - passo / 2 + 1.2, u + passo / 2 - 1.2, -c + 3, c - 3, 0.5, 20, 0.2) for u in posti])
    tasto = lambda u, w: t.box(u - passo / 2 + 1.5, u + passo / 2 - 1.5, -c + 3.3, c - 3.3, 0.55, w, 0.6)  # noqa: E731
    nebbia = tasto(posti[0], 4.6 if variante == "buona" else 2.4)
    # Simbolo: mezzo faro e tre raggi inclinati.
    segno = [t.lastra([(u, -4), (u + 4, -3), (u + 5.5, 0), (u + 4, 3), (u, 4)], 4.65, 4.85, 0) for u in (posti[0],)]
    segno += [t.lastra([(posti[0] - 7, v - 1.6), (posti[0] - 1.2, v - 0.4), (posti[0] - 1.2, v + 0.4), (posti[0] - 7, v - 0.8)], 4.65, 4.85, 0) for v in (-2.5, 0.2, 2.9)]
    voci = [(corpo, "corpo", PLASTICA), (nebbia, "fendinebbia", GRIGIO), (unisci([tasto(u, 4.2) for u in posti[1:]], "tasti"), "tasti", ((0.09, 0.09, 0.10), 0, 0.5))]
    if variante == "buona":
        voci.append((unisci(segno, "segni"), "segni", ((0.25, 0.75, 0.35), 0, 0.5)))
    return finito(ID, voci)


if __name__ == "__main__":
    genera(ID, crea)
