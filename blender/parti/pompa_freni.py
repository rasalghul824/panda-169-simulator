"""Pompa freni tandem: due camere, due uscite M10x1, due attacchi per il serbatoio. Nasce in sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import ACCIAIO, ALLUMINIO, GOMMA, asta, bocca, finito, giro, meno, piastra, somma  # noqa: E402
from freni import AVANTI, DX, POMPA, SU, USCITE_POMPA  # noqa: E402
from minuteria import genera, quote  # noqa: E402
from mathutils import Matrix  # noqa: E402
from shapely.geometry import Point  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ID = "pompa_freni"
ATTACCHI = (40.0, 100.0)  # del serbatoio, dalla flangia


def crea(variante="nuova"):
    q = quote(ID)
    r, i = q["diametro_pistone"] / 2, q["interasse_fori"] / 2
    corpo = giro([(0, 0), (19, 0), (19, 14), (17, 17), (17, q["lunghezza"] - 3), (14, q["lunghezza"]), (0, q["lunghezza"])], POMPA, AVANTI, 64)
    sagoma = unary_union([Point(0, 0).buffer(24, 32), Point(-i, 0).buffer(12, 24), Point(i, 0).buffer(12, 24)]).convex_hull
    flangia = piastra(list(sagoma.exterior.coords)[:-1], POMPA, DX, SU, 10, 0.8)
    if DX.cross(SU).dot(AVANTI) < 0:
        flangia.data.transform(Matrix.Translation((0, 0.010, 0)))
    pezzi = [corpo, flangia] + [asta(u - DX * 27, u, 9, 40, 0.6) for u in USCITE_POMPA]
    pezzi += [asta(POMPA + AVANTI * a, POMPA + AVANTI * a + SU * 27, 11, 40, 0.8) for a in ATTACCHI]
    corpo = somma(pezzi)
    vuoti = [giro([(0, -10), (r + 0.05, -10), (r + 0.05, q["lunghezza"] - 12), (0, q["lunghezza"] - 8)], POMPA, AVANTI, 64)]
    vuoti += [asta(POMPA + DX * d * i - AVANTI * 20, POMPA + DX * d * i + AVANTI * 40, 4.5, 32, 0.1) for d in (-1, 1)]
    vuoti += [asta(POMPA + AVANTI * a + SU * 12, POMPA + AVANTI * a + SU * 60, 7.0, 40, 0.1) for a in ATTACCHI]
    vuoti += [asta(POMPA + AVANTI * a, POMPA + AVANTI * a + SU * 30, 1.5, 16, 0.1) for a in ATTACCHI]
    meno(corpo, vuoti + [bocca(u, DX) for u in USCITE_POMPA])
    meno(corpo, [asta(u - DX * 27, u - DX * 10, 1.4, 16, 0.1) for u in USCITE_POMPA])
    # Due pistoni in fila, ognuno con la sua camera davanti.
    pistoni = []
    for n, (a, c) in enumerate(((8.0, 48.0), (62.0, 100.0))):
        pistoni.append((giro([(0, a), (r - 1, a), (r, a + 1), (r, a + 9), (r - 2, a + 10), (r - 2, c - 9), (r, c - 8), (r, c - 1), (r - 1, c), (0, c)], POMPA, AVANTI, 48), "pistone_%s" % "ab"[n], ACCIAIO))
    vecchia = variante != "nuova"
    return finito(ID, [(corpo, "alluminio", ALLUMINIO if not vecchia else ((0.30, 0.24, 0.17), 0.5, 0.8))] + pistoni)


if __name__ == "__main__":
    genera(ID, crea)
