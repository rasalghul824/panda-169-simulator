"""Pescante: tubo dalla pompa al centro della coppa, con campana e retina. Assi del motore."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, FONDO, LAVORATO, P, SU, cil, fondi, giro, meno, pezzo, tubo_cavo  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "pescante_olio"


def crea(variante="nuovo"):
    q = quote(ID)
    r, rr = q["diametro_tubo"] / 2, q["diametro_retina"] / 2
    fondo = FONDO - quote("coppa_olio")["profondita"] + quote("coppa_olio")["spessore_lamiera"] + q["distanza_fondo"]
    linea = [P(-38, 174.5, 0), P(-88, 174.5, 0), P(-88, 120, 0), P(-89, 60, 0), P(fondo + 14, 60, 0)]
    o = tubo_cavo(linea, r - 0.05)
    campana = giro([(0, 0), (r + 2, 0), (rr, -10), (rr, -14), (rr - 1.5, -14), (rr - 1.5, -10.8), (r + 1, -1.5), (0, -1.5)], P(fondo + 14, 60, 0), SU, 64)
    fondi(o, campana)
    fondi(o, cil(P(-54, 174.5, 0), SU, 0, 2, r + 0.4, 48, 0.1))
    maglia = giro([(0, 0.6), (rr - 1.7, 0.6), (rr - 1.7, 1.4), (0, 1.4)], P(fondo, 60, 0), SU, 48)
    if variante == "nuovo":
        fori = [cil(P(fondo - 3, 60 + 5.4 * a, 5.4 * c), SU, 0, 8, 1.9, 8, 0) for a in range(-4, 5) for c in range(-4, 5) if math.hypot(a, c) * 5.4 < rr - 5]
        meno(maglia, fori)
    return pezzo(ID, [(o, "acciaio", ACCIAIO_SCURO), (maglia, "retina", LAVORATO if variante == "nuovo" else ((0.05, 0.035, 0.02), 0.0, 0.8))])


if __name__ == "__main__":
    genera(ID, crea)
