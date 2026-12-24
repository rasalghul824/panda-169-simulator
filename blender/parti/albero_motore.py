"""Albero motore: cinque perni di banco, quattro di biella, otto contrappesi, codolo per la distribuzione e flangia per il volano. Assi del motore, cilindro 1 al PMS."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, BANCO, CILINDRI, DX, FACCIA_VOLANO, IND, LAVORATO, MANOVELLA, P, Point, Polygon, R_FORI_ALBERO, SX, VITI_VOLANO, affinity, asta, cil, dipingi, fase_cilindro, fetta, filettato, fondi, giro, meno, pezzo, scatola, unary_union  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "albero_motore"


def braccio(q, gradi):
    """Sagoma (su, indietro) di una spalla: abbraccia i due perni e si allarga dalla parte opposta."""
    m, rc = MANOVELLA, q["raggio_contrappesi"]
    corpo = unary_union([Point(m, 0).buffer(29, 32), Point(0, 0).buffer(33, 32)]).convex_hull
    arco = [(rc * math.cos(math.radians(a)), rc * math.sin(math.radians(a))) for a in range(118, 243, 4)]
    return affinity.rotate(corpo.union(Polygon([(8, 30), *arco, (8, -30)])).buffer(-3).buffer(3), gradi, origin=(0, 0))


def crea(variante="nuovo"):
    q = quote(ID)
    rb, rm, lato = q["diametro_banco"] / 2, q["diametro_biella"] / 2, 27.4
    pezzi = []
    for i, y in enumerate(CILINDRI):
        g = fase_cilindro(i)
        for s in (-1, 1):
            a, c = sorted((y + s * lato, y + s * 13.0))
            pezzi.append(fetta(braccio(q, g), a, c, 1.2))
        pezzi.append(cil(P(math.cos(math.radians(g)) * MANOVELLA, y, 0), DX, -16, 16, rm, 96, 0.1))
    pezzi += [cil((0, 0, 0), DX, y - 14, y + 14, rb, 96, 0.1) for y in BANCO[1:4]]
    pezzi.append(giro([(0, 142), (rb, 142), (rb, 167.6), (21, 167.6), (21, 190.4), (15, 190.4), (15, 213), (14, 214), (0, 214)], (0, 0, 0), DX, 96))
    rf = q["diametro_flangia"] / 2
    pezzi.append(giro([(0, 142), (rb, 142), (rb, 168.06), (rf, 168.06), (rf, 183.5), (rf - 0.5, 184), (0, 184)], (0, 0, 0), SX, 96))
    o = pezzi[0]
    for p in pezzi[1:]:
        fondi(o, p)
    fori = [filettato("vite_volano", P(r, FACCIA_VOLANO - 9, s), SX, 7, 22, 1) for r, s in VITI_VOLANO]
    fori += [filettato("vite_ingranaggio", (0, 218, 0), DX, 2, 46, 2), cil((0, 0, 0), SX, 172, 200, 10, 48, 0.1)]
    fori += [scatola(-30, 30, 168.6, 189, s * 19 if s > 0 else -40, 40 if s > 0 else -19, 0) for s in (-1, 1)]
    fori += [cil(P(math.cos(math.radians(fase_cilindro(i))) * MANOVELLA, y, 0), IND, -30, 1, 2.5, 20, 0.1) for i, y in enumerate(CILINDRI)]
    # Olio: dal perno di banco, dentro il braccio, fino al perno di biella.
    fori += [cil(P(0, y, 0), IND, -30, 1 if k < 4 else 30, R_FORI_ALBERO, 20, 0.1) for k, y in enumerate(BANCO)]
    fori += [asta(P(math.cos(math.radians(fase_cilindro(i))) * MANOVELLA, y, 0), P(0, BANCO[i], 0), R_FORI_ALBERO, 20, 0.1) for i, y in enumerate(CILINDRI)]
    meno(o, fori)
    centri = [(MANOVELLA * math.cos(math.radians(fase_cilindro(i))), y) for i, y in enumerate(CILINDRI)]
    banco = lambda c, n: abs(n[1]) < 0.2 and math.hypot(c[0], c[2]) < rb + 0.03 and math.hypot(c[0], c[2]) > 10  # noqa: E731
    biella = lambda c, n: abs(n[1]) < 0.2 and any(abs(c[1] - y) < 13.1 and abs(math.hypot(c[0] - u, c[2]) - rm) < 0.1 for u, y in centri)  # noqa: E731
    segnati = LAVORATO if variante == "nuovo" else ((0.50, 0.33, 0.18), 1.0, 0.7)
    dipingi(o, "acciaio", ACCIAIO_SCURO, ("perni_biella", segnati, biella), ("perni_banco", LAVORATO, banco))
    return pezzo(ID, [(o,)])


if __name__ == "__main__":
    genera(ID, crea)
