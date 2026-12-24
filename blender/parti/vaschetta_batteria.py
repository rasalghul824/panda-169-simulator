"""Vaschetta sotto la batteria; sotto c'e' supporto_batteria, sopra staffa_batteria. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import BATTERIA, finito, genera, quote, sottrai, tondo  # noqa: E402

ID = "vaschetta_batteria"


def crea(variante="nuova"):
    q, t = quote(ID), BATTERIA
    s, h = q["spessore"], q["altezza_bordo"]
    a, k = 103.5 + 3, 87.5 + 3
    vasca = t.lastra(tondo(a + s, k + s, 8), -h, s + 0.1, 0.4)
    sottrai(vasca, t.lastra(tondo(a, k, 7), -h - 10, 0.1, 0.2))
    for u in (-60, 0, 60):
        sottrai(vasca, t.cil((u, 40, -5), (u, 40, 10), 7, 24, 0.1))
    corrosa = variante != "nuova"
    return finito(ID, [(vasca, "lamiera", ((0.05, 0.05, 0.055), 0.4, 0.5) if not corrosa else ((0.45, 0.47, 0.44), 0.1, 0.95))])


if __name__ == "__main__":
    genera(ID, crea)
