"""Leva della frizione: albero verticale nella campana, forcella spinata con due punte sul reggispinta, leva esterna per il cavo. In sede, pedale su. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import ACCIAIO_SCURO, ALBERO_FRIZIONE, ORECCHIE, P, LineString, PATTINO, Point, SU, cil, fondi, genera, pezzo, piastra_su, quote, sottrai  # noqa: E402

ID = "forcella_frizione"


def crea(variante="nuova"):
    q = quote(ID)
    r, l, e = q["diametro_albero"] / 2, q["braccio_interno"], q["braccio_esterno"]
    z0, s0 = ALBERO_FRIZIONE
    rp = s0 + PATTINO - ORECCHIE - 0.04
    o = cil(P(0, -s0, z0), SU, -62, 152, r, 48, 1.0)
    forca = cil(P(0, -s0, z0), SU, -27, 27, r + 2, 48, 0.6)
    for v in (-1, 1):
        a, c = sorted((v * 19.6, v * 27.4))
        fondi(forca, piastra_su(Point(z0, s0).buffer(r + 1.6, 24).union(LineString([(z0, s0 + PATTINO), (z0 + l, s0 + PATTINO)]).buffer(rp, 24)), a, c))
    sottrai(forca, cil(P(0, -s0, z0), SU, -40, 40, r + 0.03, 48, 0.1))
    leva = Point(z0, s0).buffer(r + 4, 24).union(Point(z0 - e, s0).buffer(8, 24)).convex_hull
    fondi(o, piastra_su(leva, 145.0, 151.0))
    sottrai(o, cil(P(0, -s0, z0 - e), SU, 140, 156, 3.5, 32, 0.1))
    tinta = ACCIAIO_SCURO if variante == "nuova" else ((0.26, 0.13, 0.07), 0.3, 0.85)
    return pezzo(ID, [(o, "albero", tinta), (forca, "forcella", tinta)])


if __name__ == "__main__":
    genera(ID, crea)
