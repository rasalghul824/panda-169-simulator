"""Quadro strumenti (E50): tachimetro, due lancette piccole, spie. In sede, guarda chi guida."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import E50, GRIGIO, NERO, PLASTICA, V, finito, fondi, genera, presa, quote, sottrai, tondo, unisci  # noqa: E402

ID = "quadro_strumenti"


def crea(variante="nuovo"):
    q, t = quote(ID), E50                 # w = avanti: le facce che si leggono stanno dal lato -w
    a, k, s = q["larghezza"] / 2, q["altezza"] / 2, q["spessore"]
    cassa = t.lastra(tondo(a, k, 40, 8), s - 55 + 4, s - 29, 1.5)
    prese = unisci([presa(p, 8.1) for p in ("E50", "E50 B")], "prese")
    cornice = t.lastra(tondo(a + 3, k + 3, 42, 8), -16, 3.9, 1.2)
    sottrai(cornice, t.lastra(tondo(a - 6, k - 6, 36, 8), -30, 1, 0.3))
    acceso = variante == "nuovo"
    fondo = t.lastra(tondo(a - 6.5, k - 6.5, 36, 8), 0, 0.9, 0.1)
    segni, lancette, spie = [], [], []
    for u, v, r, n, ang in ((0, 0, 50, 19, 215), (86, 0, 32, 9, 200), (-86, 0, 32, 9, 150)):
        for i in range(n):
            g = math.radians(-40 + 260 * i / (n - 1))
            c = V((math.cos(g), math.sin(g)))
            segni.append(t.lastra([(u + c.x * r0 + d * -c.y, v + c.y * r0 + d * c.x) for r0, d in ((r - 7, -0.8), (r, -0.8), (r, 0.8), (r - 7, 0.8))], -0.5, -0.05, 0))
        g = math.radians(ang)
        c = V((math.cos(g), math.sin(g)))
        l = t.lastra([(u + c.x * r0 - d * c.y, v + c.y * r0 + d * c.x) for r0, d in ((-6, -1.6), (r - 9, -0.7), (r - 9, 0.7), (-6, 1.6))], -4, -3, 0.1)
        fondi(l, t.cil((u, v, -5), (u, v, -0.1), 5, 24, 0.4))
        lancette.append(l)
    for i in range(6):
        spie.append(t.cil((-40 + 16 * i, -k + 13, -0.6), (-40 + 16 * i, -k + 13, -0.05), 4, 20, 0.1))
    return finito(ID, [(cassa, "cassa", PLASTICA), (prese, "prese", GRIGIO), (cornice, "cornice", NERO), (fondo, "fondo", ((0.02, 0.02, 0.025), 0, 0.6)), (unisci(segni, "segni"), "segni", ((0.9, 0.9, 0.88), 0, 0.5) if acceso else ((0.25, 0.25, 0.25), 0, 0.6)),
                       (unisci(lancette, "lancette"), "lancette", ((0.8, 0.12, 0.03), 0, 0.4)), (unisci(spie, "spie"), "spie", ((0.7, 0.08, 0.03), 0, 0.4) if acceso else ((0.06, 0.03, 0.03), 0, 0.5))])


if __name__ == "__main__":
    genera(ID, crea)
