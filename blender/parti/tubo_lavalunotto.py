"""Tubo del lavalunotto: dalla pompa davanti al soffietto destro, e dentro il portellone fino all'ugello. In sede. Il pezzo che si piega lo disegna il gioco; la strada sulla scocca la trova strumenti/percorso_lavalunotto.py."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import json  # noqa: E402

import portellone_comune as T  # noqa: E402
from auto import morbida, tubo  # noqa: E402
from elettrico import NASTRO  # noqa: E402
from porte import A, IND, M, Vector, asta, finito, fondi, genera, meno, quote, scatola, z_portellone  # noqa: E402

ID = "tubo_lavalunotto"


def crea(variante="buono"):
    r = quote(ID)["diametro"] / 2
    a, b = T.PASSA_T
    giu = [Vector(p) for p in json.loads((Path(__file__).resolve().parents[2] / "game/dati/lavalunotto.json").read_text(encoding="utf-8"))["punti"]]
    # Come i fili a sinistra: su per il montante, curva, gommino.
    y = 2 * M - T.INNESTO_P.y
    cima = morbida([giu[1], giu[0], A(1150.0, y, 2566.0), A(1170.0, y, 2572.0), A(1172.0, y - 2.0, 2587.0), A(1188.0, y - 36.0, 2600.0), a - IND * 4.0], 12.0, 4.0)
    scocca = tubo([*reversed(cima), *giu[2:]], r, 12)
    fondi(scocca, asta(a - IND * 5.0, a - IND * 0.2, 8.6, 32, 0.5))
    meno(scocca, [asta(giu[-1] - (giu[-2] - giu[-1]).normalized() * 0.1, giu[-1] + (giu[-2] - giu[-1]).normalized() * 9.0, 2.45, 20, 0)])
    su, z = T.UGELLO_P, z_portellone(T.UGELLO_P, 0.0)
    f = lambda s, d, k: A(s, M + d, z_portellone(s, d) - k)  # noqa: E731
    strada = [b + IND * 0.2, f(1168.0, 527.0, 22.0), f(1188.0, 500.0, 23.0), f(1192.0, 400.0, 23.0), f(1193.0, 250.0, 23.0), f(1199.0, 90.0, 25.0), f(1207.0, 34.0, 27.0), f(su, 11.0, 27.5), A(su, M + 1.5, z - 23.5), A(su, M, z - 17.0), A(su, M, z - 9.0)]
    dentro = tubo(morbida(strada, 9.0, 3.0), r, 14)
    meno(dentro, [asta(A(su, M, z - 17.4), A(su, M, z - 5.0), quote("ugello_lavalunotto")["diametro_attacco"] / 2 + 0.05, 28, 0), asta(A(su, M, z - 14.6), A(su, M, z - 12.9), quote("ugello_lavalunotto")["diametro_attacco"] / 2 + 0.25, 28, 0)])
    if variante != "buono":
        c = f(1190.0, 450.0, 23.0)                  # strappo quasi passante
        meno(dentro, [scatola(1100.0, -c.x + 1.2, M + 447.0, M + 453.0, 2500.0, 2800.0, 0)])
    return finito(ID, [(scocca, "scocca", NASTRO), (dentro, "portellone", NASTRO)])


if __name__ == "__main__":
    genera(ID, crea)
