"""Gommino antivibrante del radiatore, con la gola per la lamiera. Asse lungo Z, centrato."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from raffreddamento import GOMMA, finito, genera, quote, tornito  # noqa: E402

ID = "gommino_radiatore"


def crea(variante="nuovo"):
    q = quote(ID)
    r0, r1, h = q["diametro_foro"] / 2 + 0.05, q["diametro_esterno"] / 2, q["altezza"] / 2
    k = 0 if variante == "nuovo" else 1.8
    o = tornito("gommino", [(r0, -h), (r1 - 1.5, -h), (r1 + k, -h + 1.5), (r1 + k, -2), (r1 - 4, -2), (r1 - 4, 1), (r1, 1), (r1, h - k - 1.5), (r1 - 1.5, h - k), (r0, h - k)], 48)
    return finito(ID, [(o, "gomma", GOMMA if not k else ((0.09, 0.085, 0.075), 0.0, 0.9))])


if __name__ == "__main__":
    genera(ID, crea)
