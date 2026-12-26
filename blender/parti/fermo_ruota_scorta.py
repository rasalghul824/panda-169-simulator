"""Fermo della ruota di scorta: pomello e perno che si avvita nel pianale passando dal foro del cerchio. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import math  # noqa: E402

import scorta as R  # noqa: E402
from auto import giro  # noqa: E402
from minuteria import gambo  # noqa: E402
from porte import A, M, PLASTICA_NERA, SU, ZINCATO, asta, finito, fondi, genera, meno, quote, scatola  # noqa: E402

ID = "fermo_ruota_scorta"


def crea(variante="buono"):
    q = quote(ID)
    r, n, k = q["diametro_filetto"] / 2, q["lunghezza"], q["diametro_pomello"] / 2
    p = R.centro(R.SOTTO_POMELLO)
    perno = giro([*gambo(r, q["passo_filetto"], n), (r - 0.8, 9.0), (0, 9.0), (0, -n)], p, SU, 36)
    pomello = giro([(0, 0.0), (k - 6.0, 0.0), (k - 5.0, 1.0), (k - 5.0, 5.0), (12.0, 7.0), (12.0, 14.0), (10.0, 16.0), (0, 16.0)], p, SU, 48)
    for i in range(4):                              # quattro razze per le dita
        a = math.pi / 2 * i
        c, s = math.cos(a), math.sin(a)
        fondi(pomello, asta(A(R.SOTTO_POMELLO + 6.0, M + 6.0 * s, R.ZR + 6.0 * c), A(R.SOTTO_POMELLO + 6.0, M + (k - 5.0) * s, R.ZR + (k - 5.0) * c), 5.0, 20, 1.0))
    meno(pomello, [asta(R.centro(R.SOTTO_POMELLO - 5.0), R.centro(R.SOTTO_POMELLO + 9.1), r - 0.75, 36, 0)])
    if variante != "buono":
        meno(pomello, [scatola(R.SOTTO_POMELLO - 5.0, R.SOTTO_POMELLO + 30.0, M + 3.7, M + 40.0, R.ZR + 7.7, R.ZR + 40.0, 0)])
    return finito(ID, [(perno, "perno", ZINCATO), (pomello, "pomello", PLASTICA_NERA)])


if __name__ == "__main__":
    genera(ID, crea)
