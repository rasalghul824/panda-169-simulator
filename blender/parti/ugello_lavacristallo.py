"""Ugello sul cofano: testa bassa, gambo a scatto, attacco del tubo. y=0 = pelle del cofano, testa verso +Y, getto verso +Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import asta, finito, giro, meno, piastra  # noqa: E402
from comune import fondi  # noqa: E402
from minuteria import genera, quote  # noqa: E402
from mathutils import Vector  # noqa: E402

ID = "ugello_lavacristallo"

V = lambda p: Vector((p[0], p[2], -p[1]))                   # disegnato con z in alto: le forme di auto.py usano gli assi del gioco, y in alto  # noqa: E731


def crea(variante="buono"):
    q = quote(ID)
    a, b, h, r = q["larghezza"] / 2, q["lunghezza"] / 2, q["altezza"], q["diametro_gambo"] / 2
    # Testa a cuneo: bassa davanti, alta dietro, dove escono i getti.
    o = piastra([(-b, 0.05), (b, 0.05), (b, 2.5), (-b + 4.0, h), (-b, h - 2.0)], V((-a, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), 2 * a, 1.0)
    fondi(o, giro([(0, 2.0), (r, 2.0), (r, -3.0), (r + 1.0, -3.4), (r - 0.6, -6.5), (r - 1.4, -7.0), (r - 1.4, -26.0), (0, -26.0)], V((0, 0, 0)), V((0, 0, 1)), 36))
    fondi(o, asta(V((0, 0, -25.0)), V((0, 0, -36.0)), 1.9, 24, 0.3))
    if variante == "buono":
        meno(o, [asta(V((x, -b - 5.0, h - 4.4)), V((x, -b + 5.0, h - 5.4)), 0.7, 16, 0) for x in (-5.0, 5.0)])
        return finito(ID, [(o, "plastica", ((0.03, 0.03, 0.032), 0.0, 0.6))])
    calcare = asta(V((-5.0, -b - 1.0, h - 4.6)), V((-5.0, -b - 0.05, h - 4.6)), 1.8, 16, 0.3)
    fondi(calcare, asta(V((5.0, -b - 0.9, h - 4.8)), V((-5.0, -b - 0.95, h - 4.6)), 0.9, 12, 0))
    return finito(ID, [(o, "plastica", ((0.05, 0.05, 0.05), 0.0, 0.8)), (calcare, "calcare", ((0.8, 0.8, 0.76), 0.0, 0.9))])


if __name__ == "__main__":
    genera(ID, crea)
