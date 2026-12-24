"""Scatola: porta i cuscinetti dietro, l'altra meta' del differenziale e la torretta del comando. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import ASTE, C, CAVO_CORONA, CAVO_INGRANAGGI, COMANDO, COPERCHIO, DIFF, DX, FACCIA_SCATTO, FONDO_SCATOLA, FONDO_TAPPO, FUORI_CORONA, FUORI_INGRANAGGI, FUORI, G, GETTO, I20, I20_VERSO, IND, L, LAVORATO, P, PIANO_CAMPANA, PIASTRA_CAVI, PRIMARIO, QTS, R_SFERA, SECONDARIO, SU, S_SCATTO, SX, TAPPI, TESTA_CAMBIO, TESTA_COPERCHIO, TETTO, VELOCITA, VELOCITA_VERSO, VITI_CAMBIO, VITI_COPERCHIO, VITI_STAFFA, VITI_SUPPORTO, VITI_TELAIO, Z_ASTE, cil, dipingi, filettato, fondi, genera, meno, passante, pezzo, foro, quote, scatola, tondo, unary_union  # noqa: E402

ID = "scatola_cambio"


def crea(variante="nuova"):
    c, f = PIANO_CAMPANA, FONDO_SCATOLA
    o = L(unary_union([FUORI] + [tondo(v, 10) for v in VITI_CAMBIO]).buffer(6).buffer(-6), c, TESTA_CAMBIO, 0.6)
    fondi(o, L(FUORI_INGRANAGGI.buffer(-0.3), c + 6, f - 4, 0.8))
    fondi(o, L(FUORI_CORONA.buffer(-0.35), c + 5, 299, 0.8))
    fondi(o, G(DIFF, [(0, 290), (86, 290), (86, 299), (42, 312), (37, 316), (37, 325.5), (0, 325.5)], 96))
    fondi(o, L(COPERCHIO.buffer(16).union(FUORI_INGRANAGGI), 450, f, 0.8))
    zc, sc = COMANDO
    fondi(o, cil(P(0, -sc, zc), SU, 76, 108, 13, 48, 1.0))
    for z, s in VITI_STAFFA:
        fondi(o, cil(P(0, -s, z), SU, 79, PIASTRA_CAVI[0], 9, 48, 0.6))
    fondi(o, scatola(48, TETTO, -452, -383, 12, 72, 1.0))
    for (u, z), v, s in TAPPI.values():
        fondi(o, cil(P(u, -s, z), v, -14, 0, 17, 48, 0.8))
    fondi(o, cil(I20, I20_VERSO, -11, 0, 14, 48, 0.6))      # borchia dell'interruttore della retromarcia
    fondi(o, cil(VELOCITA, VELOCITA_VERSO, -13, 0, 16, 48, 0.8))      # borchia del sensore di velocita'
    meno(o, [L(CAVO_INGRANAGGI, c - 10, 447, 0), L(CAVO_CORONA, c - 10, 294, 0)])
    # Colonnine per il telaio delle forcelle.
    for u, z in VITI_TELAIO:
        fondi(o, L(tondo((u, z), 8.5).union(tondo((u, z + 12), 8.5)).convex_hull, 303, 335, 0.4))
    rq = {k: quote("cuscinetto_" + k)["diametro_esterno"] / 2 + 0.04 for k in ("primario", "secondario", "differenziale")}
    utensili = [C(PRIMARIO, 430, 462.03, rq["primario"], 96, 0.1), C(PRIMARIO, 430, 480, 20, 64, 0.1), C(SECONDARIO, 430, 462.03, rq["secondario"], 96, 0.1), C(SECONDARIO, 430, 480, 25, 64, 0.1),
                C(DIFF, 280, 314.03, rq["differenziale"], 96, 0.1), C(DIFF, 280, 340, 19, 64, 0.1), C(DIFF, 314.95, 340, quote("paraolio_semiasse")["diametro_esterno"] / 2 + 0.02, 96, 0.1),
                cil(P(0, -sc, zc), SU, 60, 120, quote("albero_comando")["diametro"] / 2 + 0.04, 48, 0.1)]
    utensili += [C((u, Z_ASTE), 430, 480, 5.55, 32, 0.1) for k, u in ASTE.items()]
    # Scatti: foro della sfera e della molla, poi il filetto del grano. Sede del sensore di velocita'.
    utensili += [cil(P(u, -S_SCATTO, 0), IND, Z_ASTE, FONDO_TAPPO + 3, R_SFERA + 0.12, 32, 0.05) for u in ASTE.values()]
    utensili += [foro(QTS, P(u, -S_SCATTO, FACCIA_SCATTO), IND, QTS["lunghezza_filetto"] + 0.6, 0) for u in ASTE.values()]
    utensili += [cil(P(u, -S_SCATTO, 0), IND, FACCIA_SCATTO - 0.4, FACCIA_SCATTO + 8, 4.6, 32, 0.05) for u in ASTE.values()]
    qv = quote("sensore_velocita")
    utensili += [foro(qv, VELOCITA, VELOCITA_VERSO, qv["lunghezza_filetto"] + 3), cil(VELOCITA, VELOCITA_VERSO, -20, 2, 7.6, 48, 0.1)]
    utensili += [passante(P(u, -TESTA_CAMBIO, z), SX, 4.3, -20, 40) for u, z in VITI_CAMBIO]
    utensili += [filettato("vite_coperchio_quinta", P(u, -TESTA_COPERCHIO, z), SX, 1, 14, 2) for u, z in VITI_COPERCHIO]
    utensili += [filettato("vite_telaio_forcelle", P(u, -297, z), DX, 5, 24, 2) for u, z in VITI_TELAIO]
    utensili += [filettato("vite_supporto_cambio", P(TETTO + 8, -s, z), SU, 7, 22, 1.5) for s, z in VITI_SUPPORTO]
    utensili += [filettato("vite_staffa_cavi", P(PIASTRA_CAVI[1], -s, z), SU, 3, 17, 1.0) for z, s in VITI_STAFFA]
    utensili += [cil(P(u, -s, z), v, -1.6, 3, 11.1, 48, 0.1) for (u, z), v, s in TAPPI.values()]
    utensili += [filettato("tappo_cambio", P(u, -s, z), v, -2, 13, 6) for (u, z), v, s in TAPPI.values()]
    utensili.append(foro(quote("interruttore_retromarcia"), I20, I20_VERSO, 14))
    if variante != "nuova":   # crepa che parte dalla sede del differenziale
        from cambio import LineString
        utensili.append(L(LineString([(DIFF[0] - 36, DIFF[1] - 20), (DIFF[0] - 52, DIFF[1] - 24), (DIFF[0] - 58, DIFF[1] - 38), (DIFF[0] - 78, DIFF[1] - 44)]).buffer(0.5), 285, 330, 0))
    meno(o, utensili)
    piani = lambda k, n: abs(n[1]) > 0.99 and (-k[1] < c + 0.05 or -k[1] > f - 0.05)  # noqa: E731
    dipingi(o, "alluminio", GETTO, ("lavorato", LAVORATO, piani))
    return pezzo(ID, [(o,)])


if __name__ == "__main__":
    genera(ID, crea)
