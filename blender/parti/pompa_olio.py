"""Pompa olio a rotori sul codolo dell'albero, con paraolio anteriore. Assi del motore."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import FONDO_VALVOLA, VERSO_VALVOLA, VALVOLA_OLIO, foro as foro_vite, ACCIAIO_SCURO, DX, FONDO, GETTO, GIU, GOMMA, LAVORATO, MEZZO_BLOCCO, P, Point, Polygon, SU, VITI_COPPA, VITI_POMPA_OLIO, affinity, box, cil, fetta, fondi, fora_olio, giro, meno, passante, pezzo, sottrai, unary_union  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "pompa_olio"


ECCENTRICITA = 2.6


def rotori(q):
    """Sagome (su, indietro) del rotore interno e del foro di quello esterno: il secondo e' l'inviluppo del primo che gli rotola dentro."""
    n, e = int(q["denti_interni"]), ECCENTRICITA
    r = lambda a: 26.6 + e * math.cos(n * a)  # noqa: E731
    interno = Polygon([(r(a) * math.cos(a), r(a) * math.sin(a)) for a in (2 * math.pi * k / 240 for k in range(240))])
    giri = [affinity.translate(affinity.rotate(interno, -a / n, origin=(0, 0), use_radians=True), e * math.cos(a), e * math.sin(a)) for a in (2 * math.pi * n * k / 720 for k in range(720))]
    return interno, unary_union(giri).buffer(0.06).simplify(0.02)


def crea(variante="nuova"):
    q = quote(ID)
    interno, foro = rotori(q)
    rs, fondo = q["diametro_paraolio"] / 2, MEZZO_BLOCCO + q["spessore"]
    sagoma = unary_union([Point(0, 0).buffer(50, 48), box(FONDO, -92, -36, 92)]).convex_hull.intersection(box(FONDO, -95, 60, 95))
    o = fetta(sagoma, MEZZO_BLOCCO, 180, 0.6)
    fondi(o, fetta(box(FONDO, -92, -36, 92), 172, fondo, 0.8))
    fondi(o, giro([(0, 172), (32, 172), (32, 188.5), (30.5, fondo), (0, fondo)], (0, 0, 0), DX, 64))
    e = P(-ECCENTRICITA, 0, 0)
    vuoti = [cil((0, 0, 0), DX, 160, 171.0, 38.05, 64, 0.1), cil(e, DX, 160, 179.0, 32.55, 64, 0.1), cil((0, 0, 0), DX, 160, 200, rs + 0.4, 64, 0.1), cil((0, 0, 0), DX, 181.0, 200, rs + 6, 64, 0.1)]
    vuoti += [cil(P(-60, 174.5, 0), SU, 0, 34, 8.05, 32, 0.1)]
    vuoti += [passante(P(u, 180, z), DX, 3.2, -1, 20) for u, z in VITI_POMPA_OLIO] + [cil(P(u, 180, z), DX, 0, 20, 7.4, 32, 0.1) for u, z in VITI_POMPA_OLIO]
    vuoti += [passante(P(FONDO - 6.5, y, z), GIU, 3.05, 2, 20) for z, y in VITI_COPPA if y > 170]
    meno(o, vuoti)
    fora_olio(o, ID)
    sottrai(o, cil(VALVOLA_OLIO, VERSO_VALVOLA, -FONDO_VALVOLA, -5.0, quote("valvola_olio")["diametro_pistoncino"] / 2 + 0.1, 36, 0.1))
    sottrai(o, foro_vite(quote("valvola_olio"), VALVOLA_OLIO, VERSO_VALVOLA, 12.0))
    piastra_ = giro([(rs + 1, 168.05), (38, 168.05), (38, 170.9), (rs + 1, 170.9)], (0, 0, 0), DX, 64)
    sottrai(piastra_, cil(P(-60, 174.5, 0), SU, 0, 34, 8.05, 32, 0.1))
    ri = fetta(interno, 171.1, 178.9, 0)
    buco = Point(0, 0).buffer(rs + 0.05, 48).intersection(box(-30, -19.05, 30, 19.05))
    sottrai(ri, fetta(buco, 160, 190, 0))
    # Il foro dell'esterno e' calcolato attorno al suo centro; l'interno sta spostato di e.
    re = fetta(Point(-ECCENTRICITA, 0).buffer(32.5, 64), 171.1, 178.9, 0)
    sottrai(re, fetta(affinity.translate(foro, -ECCENTRICITA, 0), 160, 190, 0))
    labbro = giro([(rs + 0.03, 182), (rs + 5.95, 181.1), (rs + 5.95, fondo - 0.4), (rs + 3, fondo - 0.4), (rs + 1.5, 185), (rs + 0.03, 184)], (0, 0, 0), DX, 64)
    ruote = LAVORATO if variante == "nuova" else ((0.38, 0.30, 0.22), 1.0, 0.75)
    return pezzo(ID, [(o, "alluminio", GETTO), (piastra_, "piastra", ACCIAIO_SCURO), (ri, "rotore_interno", ruote), (re, "rotore_esterno", ruote), (labbro, "paraolio", GOMMA)])


if __name__ == "__main__":
    genera(ID, crea)
