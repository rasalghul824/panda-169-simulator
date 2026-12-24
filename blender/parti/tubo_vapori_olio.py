"""Tubo dei vapori d'olio, dal coperchio punterie alla scatola del filtro. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import ARIA, BORDINO, GOMMA, LUNGA_VAPORI, bocchettone, condotto, finito, genera, linea_vapori, lunghezza, quote  # noqa: E402

ID = "tubo_vapori_olio"


def crea(variante="buono"):
    q = quote(ID)
    l, r, s = linea_vapori(), q["diametro_interno"] / 2 + ARIA, q["spessore"]
    n, h = lunghezza(l), LUNGA_VAPORI - 3.1
    # Il bocchettone finisce a h dal capo: il bordino sta tra 7 e 4,5 mm dalla sua punta.
    dentro = lambda t: r + (BORDINO if h - 8.201 <= t <= h - 3.799 else 0.0)  # noqa: E731
    ds = [0, h - 9.4, h - 8.2, h - 3.8, h - 2.0, h + 3]
    k = max(8, int((n - 2 * h - 12) / 4))
    ds = sorted(ds + [n - d for d in ds] + [h + 6 + (n - 2 * h - 12) * i / k for i in range(k + 1)])
    corpo = condotto(l, [(d, dentro(min(d, n - d)), dentro(min(d, n - d)) + s) for d in ds], 32)
    voci = [(corpo, "gomma", GOMMA)]
    if variante != "buono":                         # tappo di morchia in mezzo
        voci.append((condotto(l, [(d, 2.0, r - 0.3) for d in (n / 2 - 14, n / 2 - 7, n / 2, n / 2 + 8, n / 2 + 16)], 24), "morchia", ((0.36, 0.28, 0.14), 0.0, 0.5)))
    return finito(ID, voci)


if __name__ == "__main__":
    genera(ID, crea)
