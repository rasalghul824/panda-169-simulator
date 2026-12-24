"""Manicotto di gomma tra serbatoio e bocchettone, calzato oltre i bordini. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from alimentazione import ARIA, BORDINO, CALZA_B, GOMMA, capi_manicotto, condotto, finito, genera, linea_manicotto, lunghezza, quote  # noqa: E402

ID = "manicotto_benzina"


def crea(variante="nuovo"):
    s = quote(ID)["spessore"]
    l = linea_manicotto()
    n, h = lunghezza(l), CALZA_B
    (_, _, d0), (_, _, d1) = capi_manicotto()

    def raggio(t, d):
        """Raggio interno a t mm dal bordo: segue il bordino, poi torna dritto."""
        return d / 2 + ARIA + (BORDINO if h - 8.201 <= t <= h - 3.799 else 0.0)
    passi = [0, h - 9.4, h - 8.2, h - 3.8, h - 1.6, h + 1.0]
    ds = passi + [h + 1.0 + (n - 2 * h - 2.0) * k / 12 for k in range(1, 12)] + [n - t for t in reversed(passi)]
    o = condotto(l, [(t, r, r + s) for t, r in ((t, raggio(t, d0) if t < n / 2 else raggio(n - t, d1)) for t in ds)], 64)
    if variante != "nuovo":
        from alimentazione import blocco, meno
        c = l[len(l) // 2]
        meno(o, [blocco((c.x - 24.2 * 1, c.y - 16 + 4 * k, c.z + (-1) ** k * 3), (1.6, 0.4, 5.0), 0) for k in range(8)])
    return finito(ID, [(o, "gomma", GOMMA if variante == "nuovo" else ((0.055, 0.05, 0.045), 0.0, 0.9))])


if __name__ == "__main__":
    genera(ID, crea)
