"""Tubo di depressione del servofreno: attacco sul polmone, gomma, valvola di ritegno col suo gommino. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import GOMMA, PLASTICA, asta, finito, giro, meno, tubo  # noqa: E402
from comune import fondi, materiale  # noqa: E402
from freni import ASSE_VALVOLA, BECCO_VALVOLA, FORO_VALVOLA, SEDE_VALVOLA, linea_depressione  # noqa: E402
from minuteria import genera, quote  # noqa: E402
from motore import ATTACCO_DEPRESSIONE, POSTO, VERSO_DEPRESSIONE  # noqa: E402

ID = "tubo_depressione"


def crea(variante="nuovo"):
    q = quote(ID)
    re, ri, rv = q["diametro_esterno"] / 2, q["diametro_interno"] / 2, q["diametro_valvola"] / 2
    linea = linea_depressione()
    gomma = tubo(linea, re, 24)
    dentro = [linea[0] - (linea[1] - linea[0]).normalized() * 4, *linea, linea[-1] + (linea[-1] - linea[-2]).normalized() * 4]
    meno(gomma, [tubo(dentro, ri, 24)])
    if variante != "nuovo":         # crepa di traverso vicino alla valvola
        k = 5
        v = (linea[k + 1] - linea[k]).normalized()
        n = v.orthogonal().normalized()
        meno(gomma, [asta(linea[k] + n * 8.0 - v.cross(n) * 14 + v * d, linea[k] + n * 8.0 + v.cross(n) * 14 + v * (d + 2.5), 2.3, 4, 0) for d in (0, 9)])
    # Gommino a cavallo della lamiera, poi la valvola infilata dentro: corpo dritto e becco di lato.
    r = FORO_VALVOLA
    gommino = giro([(7.6, -5), (12.5, -4.2), (12.5, -2.4), (r - 0.1, -2.4), (r - 0.1, 0.4), (13.5, 0.4), (13.5, 2.6), (12, 3.4), (7.6, 3.4)], SEDE_VALVOLA, ASSE_VALVOLA, 40)
    valvola = giro([(0, -10), (6, -10), (7.55, -8), (7.55, 3.45), (rv, 3.45), (rv, 17), (rv - 2, 19), (0, 19)], SEDE_VALVOLA, ASSE_VALVOLA, 40)
    becco = SEDE_VALVOLA + ASSE_VALVOLA * 9
    fondi(valvola, asta(becco, becco + BECCO_VALVOLA * 40, ri - 0.2, 32, 0.8))
    meno(valvola, [asta(becco + BECCO_VALVOLA * 12, becco + BECCO_VALVOLA * 45, ri - 2, 24, 0)])
    # Attacco rapido: abbraccia il bocchettone del polmone.
    c, v = POSTO + ATTACCO_DEPRESSIONE, VERSO_DEPRESSIONE
    attacco = giro([(6.85, 2.5), (rv, 2.5), (rv, 20), (rv - 1, 22.3), (ri - 0.2, 22.4), (ri - 0.2, 45), (ri - 2, 45), (ri - 2, 22.2), (6.85, 22.2)], c, v, 40)
    vecchio = variante != "nuovo"
    return finito(ID, [(gomma, "gomma", GOMMA if not vecchio else ((0.10, 0.095, 0.085), 0.0, 0.95)), (gommino, "gommino", GOMMA), (valvola, "valvola", ((0.16, 0.17, 0.18), 0.0, 0.45)), (attacco, "attacco", PLASTICA)])


if __name__ == "__main__":
    genera(ID, crea)
