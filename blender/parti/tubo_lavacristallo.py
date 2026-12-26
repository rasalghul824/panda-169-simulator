"""Tubo del lavacristallo: dalla pompa alla cerniera destra del cofano, poi sotto il cofano fino ai due ugelli. I due tratti si toccano sull'asse della cerniera. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import json  # noqa: E402

from auto import DATI, asta, finito, meno, morbida, tubo  # noqa: E402
from comune import fondi  # noqa: E402
from elettrico import NASTRO, V  # noqa: E402
from minuteria import genera, quote  # noqa: E402
from tergi import M, UGELLI, sotto_cofano  # noqa: E402

ID = "tubo_lavacristallo"


def crea(variante="buono"):
    r = quote(ID)["diametro"] / 2
    p = [V(x) for x in json.loads((DATI.parent / "lavacristallo.json").read_text(encoding="utf-8"))["punti"]]
    scocca = tubo([p[0] + (p[1] - p[0]).normalized() * 0.3, *p[1:]], r, 12)
    fine = (p[-1] - p[-2]).normalized()
    meno(scocca, [asta(p[-1] - fine * 9.0, p[-1] + fine * 9.0, 2.0, 20, 0)])
    # Sotto il cofano: 42 mm dentro la pelle, sotto la sua ossatura.
    z = UGELLI[1]
    g = lambda d, k=31.0, zz=z: sotto_cofano(zz, d)[0] - sotto_cofano(zz, d)[1] * k  # noqa: E731
    a, b = g(UGELLI[0], 27.6), g(-UGELLI[0], 27.6)
    via = [p[0] + V((1.6, 0, -3.6)), p[0] + V((6.0, 0, -13.0)), V((-715.0, -87.0, 168.0)), V((-712.0, -90.0, 140.0)), g(560.0, 38.0), g(480.0, 38.0), g(UGELLI[0] + 40.0, 38.0), g(UGELLI[0], 38.0)]
    cofano = tubo(morbida([*via, g(0.0, 38.0), g(-UGELLI[0] + 40.0, 38.0), g(-UGELLI[0], 36.5), b], 12.0, 4.0), r, 14)
    ramo = tubo([g(UGELLI[0], 38.0), a], r, 14)
    if variante != "buono":                      # sfilato dall'ugello di destra
        ramo = tubo(morbida([g(UGELLI[0], 38.0), g(UGELLI[0] - 6.0, 46.0), g(UGELLI[0] - 26.0, 52.0)], 6.0, 2.0), r, 14)
    fondi(cofano, ramo)
    fori = [sotto_cofano(z, d) for d in (UGELLI[0], -UGELLI[0])]
    meno(cofano, [asta(c - v * 20.0, c - v * 36.4, 1.95, 24, 0) for c, v in fori])
    return finito(ID, [(scocca, "scocca", NASTRO), (cofano, "cofano", NASTRO)])


if __name__ == "__main__":
    genera(ID, crea)
