"""Tubo dell'astina con l'astina infilata. Assi del motore."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, AV, DX, LAVORATO, P, SOTTO_TESTA, SU, Vector, fondi, giro, pezzo, scatola, sottrai, tubo, tubo_cavo  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "astina_olio"


def crea(variante="nuova"):
    q = quote(ID)
    r, S = q["diametro_tubo"] / 2, SOTTO_TESTA
    linea = [P(10, -160, -84), P(10, -160, -106), P(60, -160, -110), P(S + 90, -160, -112), P(S + 120, -160, -112)]
    o = tubo_cavo(linea, r)
    fondi(o, giro([(0, 0), (r + 3, 0), (r + 3, 12), (0, 12)], P(10, -160, -92), AV, 32))
    maniglia = giro([(0, 0.02), (6, 0.02), (7, 2), (7, 12), (3, 15), (3, 20), (0, 20)], linea[-1], SU, 32)
    anello_ = [Vector(linea[-1]) + SU * (31 + 12 * math.cos(2 * math.pi * k / 32)) + DX * (12 * math.sin(2 * math.pi * k / 32)) for k in range(4, 30)]
    fondi(maniglia, tubo(anello_, 2.4, 12))
    return pezzo(ID, [(o, "acciaio", ACCIAIO_SCURO), (maniglia, "maniglia", ((0.85, 0.62, 0.05), 0.0, 0.45)), *_astina(variante)])


def _astina(variante):
    """L'astina da leggere, mostrata accanto al tubo: le due tacche e il velo d'olio."""
    p, alto = SOTTO_TESTA + 60, 0.75 if variante == "nuova" else -0.25
    lama = scatola(p, p + 60, -176, -171, -112.6, -111.4, 0.1)
    for u in (p + 10, p + 34):
        sottrai(lama, scatola(u, u + 1.2, -180, -174.4, -120, -100, 0))
    olio = scatola(p - 0.5, p + 10 + 24 * alto, -176.5, -170.5, -111.35, -111.05, 0)
    return [(lama, "astina", LAVORATO), (olio, "olio", ((0.35, 0.18, 0.03), 0.0, 0.1))]


if __name__ == "__main__":
    genera(ID, crea)
