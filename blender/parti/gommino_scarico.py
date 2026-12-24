"""Gommino con due fori: in alto il gancio della scocca, in basso quello del tubo. Fori lungo Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scarico import Point, QM, box, estruso, finito, genera, meno, unary_union  # noqa: E402
from comune import cilindro  # noqa: E402

ID = "gommino_scarico"


def crea(variante="nuovo"):
    h, w, t, d, r = QM["altezza"] / 2, QM["larghezza"] / 2, QM["spessore"] / 2, QM["interasse_fori"] / 2, QM["diametro_foro"] / 2 + 0.02
    s = box(-h, -w, h, w).buffer(-12).buffer(12, 12)
    s = s.difference(unary_union([Point(0, v * (w + 5)).buffer(11, 16) for v in (1, -1)])).buffer(-1).buffer(1)   # vita stretta: li' la gomma lavora
    o = estruso(ID, list(s.simplify(0.02).exterior.coords)[:-1], -t, t, 1.0)
    meno(o, [cilindro((v * d, 0, -t - 5), (v * d, 0, t + 5), r, 48, 0.1) for v in (1, -1)])
    if variante != "nuovo":   # il perno del tubo ha tagliato la gomma verso il basso (+X)
        k = estruso("strappo", [(d, -3.4), (d + 7, -1.8), (h + 5, -3.0), (h + 5, 3.6), (d + 8, 2.2), (d, 3.4)], -t - 4, t + 4)
        meno(o, [k])
    return finito(ID, [(o, "gomma", ((0.022, 0.022, 0.024), 0.0, 0.75) if variante == "nuovo" else ((0.075, 0.07, 0.065), 0.0, 0.95))])


if __name__ == "__main__":
    genera(ID, crea)
