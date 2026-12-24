"""Manicotto superiore, dal termostato al radiatore. In sede, calzato sui bocchettoni."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from raffreddamento import GOMMA, finito, genera, manicotto, quote  # noqa: E402

ID = "manicotto_superiore"


def crea(variante="nuovo"):
    q = quote(ID)
    o = manicotto(ID, (q["diametro_motore"], q["diametro_radiatore"]), q["spessore"], 0.0 if variante == "nuovo" else 7.0)
    return finito(ID, [(o, "gomma", GOMMA if variante == "nuovo" else ((0.05, 0.045, 0.04), 0.0, 0.85))])


if __name__ == "__main__":
    genera(ID, crea)
