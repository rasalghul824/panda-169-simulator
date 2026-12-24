"""Manicotto inferiore, dal tubo rigido al radiatore. In sede, calzato sui bocchettoni."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from raffreddamento import GOMMA, asta, capi, finito, genera, linea, lunghezza, manicotto, math, punti_a, quote, sottrai  # noqa: E402

ID = "manicotto_inferiore"


def crea(variante="nuovo"):
    q = quote(ID)
    o = manicotto(ID, (q["diametro_tubo"], q["diametro_radiatore"]), q["spessore"], 0.0)
    colore = GOMMA
    if variante != "nuovo":     # crepe: tagli poco profondi vicino alla fascetta del radiatore
        l = linea(ID)
        n = lunghezza(l)
        for k in range(5):
            p, d = punti_a(l, [n - 31 - 2.2 * k, n - 30 - 2.2 * k])
            v = (d - p).normalized()
            t = v.orthogonal().normalized()
            t = t * math.cos(1.1 * k) + v.cross(t) * math.sin(1.1 * k)
            r = capi(ID)[1][2] / 2 + q["spessore"]
            sottrai(o, asta(p + t * r - v.cross(t) * 9, p + t * r + v.cross(t) * 9, 0.7, 8, 0.1))
        colore = ((0.10, 0.095, 0.085), 0.0, 0.95)
    return finito(ID, [(o, "gomma", colore)])


if __name__ == "__main__":
    genera(ID, crea)
