"""Puleggia dentata dell'albero a camme, denti in fase con la cinghia. Assi del motore, cilindro 1 al PMS."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, ASSE_CAMME, BIANCO, CAMME, DX, MEZZO_CINGHIA, P, Point, affinity, cil, fetta, meno, pezzo, ruota_dentata, scatola  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "puleggia_camme"


def crea(variante="nuova"):
    q = quote(ID)
    m = q["larghezza"] / 2
    o = fetta(affinity.translate(ruota_dentata(2, int(q["denti"])), ASSE_CAMME, 0), MEZZO_CINGHIA - m, MEZZO_CINGHIA + m, 0)
    scavo = Point(0, 0).buffer(51, 64).difference(Point(0, 0).buffer(18, 48))
    meno(o, [fetta(affinity.translate(scavo, ASSE_CAMME, 0), a, c, 0) for a, c in ((MEZZO_CINGHIA - m - 5, 201), (210, MEZZO_CINGHIA + m + 5))])
    meno(o, [cil(CAMME, DX, 212, 240, 16, 48, 0.1), cil(CAMME, DX, 180, 209.5, 10.53, 48, 0.1), cil(CAMME, DX, 180, 240, 5.2, 32, 0.1)])
    meno(o, [cil(P(ASSE_CAMME + 35 * math.cos(a), 0, 35 * math.sin(a)), DX, 190, 230, 10, 32, 0.1) for a in (2 * math.pi * k / 5 for k in range(5))])
    tacca = scatola(ASSE_CAMME + 52, ASSE_CAMME + 57, MEZZO_CINGHIA + m + 0.02, MEZZO_CINGHIA + m + 0.8, -1.2, 1.2, 0)
    return pezzo(ID, [(o, "acciaio", ACCIAIO_SCURO), (tacca, "tacca", BIANCO)])


if __name__ == "__main__":
    genera(ID, crea)
