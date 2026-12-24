"""Manicotto a soffietto dell'aria fredda, dalla presa alla scatola. In sede."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import ARIA, BORDINO, blocco, condotto, finito, genera, linea_aria, lunghezza, meno, quote  # noqa: E402

ID = "manicotto_aria"


def crea(variante="buono"):
    q = quote(ID)
    r, s, passo = q["diametro"] / 2 + 0.15, q["spessore"], q["passo_pieghe"]
    l = linea_aria()
    n, h = lunghezza(l), 24.0

    def dentro(t):
        t = min(t, n - t)
        if t <= h:
            return r + (BORDINO if h - 8.201 <= t <= h - 3.799 else 0.0)
        return r + 1.6 * (1 - math.cos(2 * math.pi * (t - h - 6) / passo)) * min(1.0, max(0.0, (t - h - 6) / passo))
    ds = [0, h - 9.4, h - 8.2, h - 3.8, h - 2.0, h + 5]
    k = int((n - 2 * h - 12) / 1.8)
    ds = sorted(ds + [n - d for d in ds] + [h + 6 + (n - 2 * h - 12) * i / k for i in range(1, k)])
    corpo = condotto(l, [(d, dentro(d), dentro(d) + s) for d in ds], 40)
    if variante != "buono":
        p = l[len(l) // 2]
        meno(corpo, [blocco((p.x - 28, p.y, p.z), (8, 13, 1.6), 0)])
    return finito(ID, [(corpo, "gomma", ((0.05, 0.05, 0.052), 0.0, 0.7))], 50)


if __name__ == "__main__":
    genera(ID, crea)
