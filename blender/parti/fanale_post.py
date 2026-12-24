"""Fanale posteriore destro: stop, freccia, retromarcia. In sede; il sinistro lo specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import Terna, F31, GRIGIO, OSSIDO, OTTONE, finito, fondi, genera, presa, quote, sottrai, tondo  # noqa: E402

ID = "fanale_post"


def crea(variante="nuovo"):
    q, t = quote(ID), F31                 # v = su, w = indietro
    a, k, n = q["larghezza"] / 2, q["altezza"] / 2, q["profondita"]
    scatola = t.lastra(tondo(a, k, 16), -n / 2 + 8, n / 2 - 14, 2)
    sottrai(scatola, t.lastra(tondo(a - 3, k - 3, 13), -n / 2 + 11, 60, 0.3))
    fondi(scatola, presa("F31", 10))
    vetri = []
    for nome, v0, v1, c in (("stop", 60, 162, (0.55, 0.01, 0.01)), ("freccia", 4, 58, (0.85, 0.33, 0.02)), ("retro", -52, 2, (0.85, 0.85, 0.85)), ("nebbia", -162, -54, (0.45, 0.01, 0.01))):
        qui = Terna(t.p(0, (v0 + v1) / 2), t.u, t.v)
        o = qui.lastra(tondo(a - 1, (v1 - v0) / 2, 12 if nome in ("stop", "nebbia") else 3), n / 2 - 13.9, n / 2, 1.5)
        vetri.append((o, nome, (c, 0, 0.15)))
    contatto = t.box(-6, 6, -34, -26, -n / 2 + 11.05, -n / 2 + 12.5, 0.2)
    return finito(ID, [(scatola, "scatola", GRIGIO), *vetri, (contatto, "contatto", OTTONE if variante == "nuovo" else OSSIDO)])


if __name__ == "__main__":
    genera(ID, crea)
