"""Flangia posteriore con il paraolio dell'albero. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import DX, FONDO, GETTO, GIU, GOMMA, MEZZO_BLOCCO, P, Point, SX, VITI_COPPA, VITI_POMPA_OLIO, box, cil, fetta, giro, meno, passante, pezzo, unary_union  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "flangia_paraolio"


def crea(variante="nuova"):
    q = quote(ID)
    r = q["diametro_paraolio"] / 2
    fine = -MEZZO_BLOCCO - q["spessore"]
    sagoma = unary_union([Point(0, 0).buffer(55, 48), box(FONDO, -92, -36, 92)]).convex_hull.intersection(box(FONDO, -95, 60, 95))
    o = fetta(sagoma, fine, -MEZZO_BLOCCO, 0.6)
    meno(o, [cil((0, 0, 0), DX, -200, -150, r + 6, 64, 0.1)] + [passante(P(u, -176, z), SX, 3.2, -10, 30) for u, z in VITI_POMPA_OLIO] + [cil(P(u, -176, z), SX, 0, 20, 7.4, 32, 0.1) for u, z in VITI_POMPA_OLIO])
    meno(o, [passante(P(FONDO - 6.5, y, z), GIU, 3.05, 2, 20) for z, y in VITI_COPPA if y < -170])
    labbro = giro([(r + 0.1, 172), (r + 5.95, 169), (r + 5.95, 180.5), (r + 3, 180.5), (r + 1.5, 175), (r + 0.1, 174)], (0, 0, 0), SX, 64)
    return pezzo(ID, [(o, "alluminio", GETTO), (labbro, "paraolio", GOMMA if variante == "nuova" else ((0.16, 0.09, 0.035), 0.0, 0.25))])


if __name__ == "__main__":
    genera(ID, crea)
