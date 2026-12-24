"""Centralina motore (M10) sulla paratia, due connettori. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import ALLUMINIO, M10, PLASTICA, finito, fondi, genera, meno, presa, quote, somma, sottrai, tondo, unisci  # noqa: E402

ID = "centralina_motore"


def crea(variante="nuova"):
    q, t = quote(ID), M10
    a, k, s = q["larghezza"] / 2, q["altezza"] / 2, q["spessore"]
    cassa = t.lastra(tondo(a, k, 6), 0, s - 6, 1.0)
    for i in range(9):
        fondi(cassa, t.box(-a + 10 + i * 18.5, -a + 14 + i * 18.5, -k + 4, k - 4, -4, 0.5, 0.4))
    sottrai(cassa, t.box(-a + 7, a - 7, -k + 7, k - 7, s - 7, s, 0.1))
    fondi(cassa, somma([t.box(-a - 14, a + 14, -k + 12, -k + 30, 2, 6, 0.6)]))
    meno(cassa, [t.cil((d * (a + 7), -k + 21, -5), (d * (a + 7), -k + 21, 10), 3.4, 24, 0.1) for d in (-1, 1)])
    prese = unisci([presa("M10 A", 26), presa("M10 B", 26)], "prese")
    for p in (-38, 38):
        sottrai(cassa, t.box(p - 9.7, p + 9.7, -32.7, 32.7, 5, s, 0))
    guasta = variante != "nuova"
    return finito(ID, [(cassa, "cassa", ALLUMINIO if not guasta else ((0.30, 0.31, 0.27), 0.5, 0.8)), (prese, "prese", PLASTICA)])


if __name__ == "__main__":
    genera(ID, crea)
