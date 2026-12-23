"""Pedale del freno col suo supporto sulla paratia. Nasce in sede, a riposo."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import ACCIAIO, GOMMA, asta, blocco, finito, giro, meno, piastra, punto, somma, tubo  # noqa: E402
from freni import DX, SERVO  # noqa: E402
from minuteria import ZINCO, genera, quote  # noqa: E402
from shapely.geometry import LineString, Point  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ID = "pedale_freno"


def crea(variante="nuovo"):
    q = quote(ID)
    p = punto("pedale_perno")
    corto, lungo_, s = q["braccio_corto"], q["braccio_lungo"], q["spessore"]
    # Disegno di fianco: u = in basso, v = indietro.
    linea = LineString([(0, 0), (corto, 0), (corto + 90, 8), (lungo_ - 70, 32), (lungo_ - 8, 30)]).buffer(13, 16)
    forma = unary_union([linea, Point(0, 0).buffer(19, 32), Point(corto, 0).buffer(16, 32)]).buffer(-3).buffer(3)
    lama = piastra(list(forma.exterior.coords)[:-1], (p.x, p.y + s / 2, p.z), (1, 0, 0), (0, 0, 1), s, 0.8)
    piede = p + type(p)((lungo_, 0, 30))
    pad = blocco((piede.x, piede.y, piede.z - 13), (22, 34, 3), 1.5)
    braccio = somma([lama, asta(p - DX * 23.5, p + DX * 23.5, 13, 48, 0.6), pad])
    pr, sp = q["diametro_perno"] / 2, q["diametro_spinotto"] / 2
    c = (p.x + corto, p.y, p.z)
    meno(braccio, [asta(p - DX * 50, p + DX * 50, pr + 0.1, 40, 0.1), asta((c[0], c[1] - 40, c[2]), (c[0], c[1] + 40, c[2]), sp + 0.1, 32, 0.1)])
    gomma = blocco((piede.x, piede.y, piede.z - 19.55), (25, 37, 3.5), 2)
    meno(gomma, [blocco((piede.x + i, piede.y, piede.z - 24.4), (2, 30, 2.4), 0.3) for i in (-15, -7.5, 0, 7.5, 15)])
    # Supporto: piastra sulla paratia (i prigionieri del servofreno la attraversano) e due fianchi col perno.
    z = SERVO.z
    i = quote("servofreno")["interasse_prigionieri"] / 2
    dorso = blocco((SERVO.x - 30, p.y, z + 4), (92, 58, 2), 0.5)
    lati = [piastra([(-118, z + 3), (55, z + 3), (55, z + 14), (-78, p.z + 18), (-118, p.z + 18)], (SERVO.x, p.y + v, 0), (1, 0, 0), (0, 0, 1), 3, 0.3) for v in (-24, 27)]
    supporto = somma([dorso] + lati)
    fori = [asta((SERVO.x + a * i, SERVO.y + d * i, z - 10), (SERVO.x + a * i, SERVO.y + d * i, z + 20), 4.6, 32, 0.1) for a in (-1, 1) for d in (-1, 1)]
    meno(supporto, fori + [asta((SERVO.x, SERVO.y, z - 10), (SERVO.x, SERVO.y, z + 20), 22.5, 48, 0.1), asta(p - DX * 60, p + DX * 60, pr + 0.1, 40, 0.1)])
    perno = asta(p - DX * 34, p + DX * 34, pr, 40, 0.6)
    spinotto = asta((c[0], c[1] - 14, c[2]), (c[0], c[1] + 14, c[2]), sp, 32, 0.6)
    return finito(ID, [(braccio, "braccio", ((0.05, 0.05, 0.055), 0.3, 0.45)), (gomma, "gomma", GOMMA), (supporto, "supporto", ZINCO), (perno, "perno", ACCIAIO), (spinotto, "spinotto", ZINCO)])


if __name__ == "__main__":
    genera(ID, crea)
