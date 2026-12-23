"""Campana: chiude il volano, porta la guida del reggispinta, i cuscinetti davanti e mezzo differenziale. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import ALBERO_FRIZIONE, AVVIAMENTO_NASO, C, DIFF, FUORI, G, GETTO, L, LAVORATO, P, PIANO_CAMPANA, PIANO_MOTORE, PRIMARIO, RINVIO, SECONDARIO, SU, SX, TESTA_CAMBIO, VITI_CAMBIO, VITI_CAMPANA, cil, dipingi, filettato, fondi, genera, lancia_avviamento, meno, passante, pezzo, piastra_su, box, quote, sottrai, tondo, unary_union  # noqa: E402

ID = "campana_cambio"


def verso(v):
    """Punto della parete piu' vicino a una vite, un poco dentro."""
    from shapely.ops import nearest_points
    from shapely.geometry import Point
    p = nearest_points(FUORI.buffer(-3), Point(*v))[0]
    return p.x, p.y


def crea(variante="nuova"):
    m, c, t = PIANO_MOTORE, PIANO_CAMPANA, quote(ID)["spessore_parete"]
    ri, rt = 130.0, 118.5
    o = G(PRIMARIO, [(0, m), (ri + t, m), (ri + t, 208), (rt + t + 1, 224), (rt + t + 1, c - 3), (0, c - 3)], 128)
    fondi(o, L(unary_union([FUORI, tondo(PRIMARIO, rt + t)] + [tondo(v, 10) for v in VITI_CAMBIO]).buffer(6).buffer(-6), 253.9, c, 0.6))
    for v in VITI_CAMPANA:
        fondi(o, L(tondo(v, 14).union(tondo((v[0] * 0.86, v[1] * 0.86), 12)).convex_hull, m, 186, 0.6))
    fondi(o, L(lancia_avviamento(), m, 180, 0.6))
    fondi(o, C(AVVIAMENTO_NASO, m + 0.02, 209, 36.5, 64, 1.5))
    fondi(o, G(DIFF, [(0, 181.4), (36.5, 181.4), (36.5, 200), (61.5, 206), (61.5, c - 1), (0, c - 1)], 96))
    for v in VITI_CAMBIO:
        fondi(o, L(tondo(v, 9.8).union(tondo(verso(v), 9)).convex_hull, 246, c - 2, 0.6))
    z0, s0 = ALBERO_FRIZIONE
    fondi(o, cil(P(0, -s0, z0), SU, 100, 141, 14, 48, 1.0))
    # Vano della frizione e del volano.
    meno(o, [G(PRIMARIO, [(0, m - 8), (ri, m - 8), (ri, 206), (rt, 222), (rt, 253), (0, 253)], 128), C(AVVIAMENTO_NASO, m - 8, 206, 31.55, 64, 0.1), C(AVVIAMENTO_NASO, m - 8, m + 0.7, quote("motorino_avviamento")["diametro_corpo"] / 2 + 1.5, 64, 0.1), G(DIFF, [(0, 211.5), (50, 211.5), (54, 215), (56, 219), (56, c + 8), (0, c + 8)], 96)])
    # Portacuscinetti, guida del reggispinta, appoggio basso della leva.
    fondi(o, G(PRIMARIO, [(0, 250), (17, 250), (18, 253.5), (31, 254.5), (31, 271), (0, 271)], 96))
    fondi(o, G(SECONDARIO, [(0, 243), (34, 243), (36, 245), (36, c - 1), (0, c - 1)], 96))
    fondi(o, C(PRIMARIO, 231, 252, quote("reggispinta")["diametro_guida"] / 2 - 0.06, 64, 0.6))
    fondi(o, cil(P(0, -s0, z0), SU, -70, -42, 13, 48, 1.0))
    fondi(o, L(box(-68, z0 - 12, -44, z0 + 12), s0 + 2, 256, 0.6))
    rs = quote("paraolio_primario")["diametro_esterno"] / 2
    utensili = [C(PRIMARIO, 225, 280, 9.6, 48, 0.1), C(PRIMARIO, 250.7, 280, rs + 0.02, 64, 0.1), C(PRIMARIO, 256, 280, quote("cuscinetto_primario")["diametro_esterno"] / 2 + 0.04, 96, 0.1),
                C(SECONDARIO, 247, 280, quote("cuscinetto_secondario")["diametro_esterno"] / 2 + 0.04, 96, 0.1), C(RINVIO, 255.9, 280, quote("perno_retro")["diametro"] / 2 + 0.02, 48, 0.1),
                C(DIFF, 170, 230, 19.0, 64, 0.1), C(DIFF, 170, 192.6, quote("paraolio_semiasse")["diametro_esterno"] / 2 + 0.04, 96, 0.1), C(DIFF, 193.95, 240, quote("cuscinetto_differenziale")["diametro_esterno"] / 2 + 0.04, 96, 0.1),
                cil(P(0, -s0, z0), SU, -62.5, 160, quote("forcella_frizione")["diametro_albero"] / 2 + 0.05, 48, 0.1), cil(P(0, -s0, z0), SU, -36, 36, 11.2, 48, 0.1), piastra_su(box(z0, s0, 6.5, 253), 18.5, 28.5, 0), piastra_su(box(z0, s0, 6.5, 253), -28.5, -18.5, 0)]
    utensili += [passante(P(u, -186, z), SX, 6.4, -20, 40) for u, z in VITI_CAMPANA] + [filettato("vite_cambio", P(u, -TESTA_CAMBIO, z), SX, 27, 46, 3) for u, z in VITI_CAMBIO]
    utensili += [passante(P(AVVIAMENTO_NASO[0] + a, -180, AVVIAMENTO_NASO[1] + d), SX, 3.4, -20, 40) for a, d in ((-30, 48), (36, -30))]
    meno(o, utensili)
    piani = lambda k, n: abs(n[1]) > 0.99 and (-k[1] < m + 0.05 or -k[1] > c - 0.05)  # noqa: E731
    dipingi(o, "alluminio", GETTO if variante == "nuova" else ((0.16, 0.13, 0.09), 0.5, 0.25), ("lavorato", LAVORATO, piani))
    return pezzo(ID, [(o,)])


if __name__ == "__main__":
    genera(ID, crea)
