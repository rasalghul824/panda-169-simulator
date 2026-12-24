"""Testata in alluminio: camere, condotti, sedi e guide, pozzetti delle punterie, supporti dell'albero a camme, prigionieri di scarico. Assi del motore."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, ALTO_TESTA, ASSE_CAMME, AV, BRONZO, CAMME, CANDELA_VERSO, CILINDRI, CIMA_ASP, DADI_COLLETTORE, DX, GETTO, IND, LAVORATO, LineString, P, PORTO, QC, QP, QVA, QVS, RIENTRO, SCARICHI, SEDE_VITE_CAMME, SEDE_VITE_TESTA, SOTTO_TESTA, SU, SUPPORTI_CAMME, SX, VALVOLE, VITI_ASPIRAZIONE, VITI_CARTER, VITI_COPERCHIO, VITI_TESTA, candela, cil, corona_olio, dipingi, filettato, fondi, fora_olio, giro, meno, passante, pezzo, piano, prigioniero, scatola, tubo_cavo, unisci  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "testata"


def condotto(y, r, verso):
    """Canale dalla sede alla faccia: verso = 1 aspirazione (dietro), -1 scarico (davanti)."""
    punti = [P(SOTTO_TESTA + RIENTRO + 5, y, 0), P(SOTTO_TESTA + 24, y, verso * 1.0), P(SOTTO_TESTA + 32, y, verso * 12), P(PORTO, y, verso * 30), P(PORTO, y, verso * 80)]
    return tubo_cavo(punti, r)


def crea(variante="nuova"):
    q = quote(ID)
    m, S = q["larghezza"] / 2, SOTTO_TESTA
    o = scatola(S, S + 62, -167.5, 167.5, -m, m, 1.0)
    fondi(o, scatola(S + 56, ALTO_TESTA, -175, 175, -57.5, 57.5, 1.2))
    for i in range(4):  # rinforzi attorno a candele e scarichi
        t = candela(i)
        fondi(o, cil(t, CANDELA_VERSO, 26, 50, 14.5, 48, 1.0))
        fondi(o, cil(P(PORTO, SCARICHI[i], 0), AV, 30, m + 0.05, 17, 48, 0.5))
    vuoti = [scatola(S + 104, ALTO_TESTA + 10, a, c, -48, 48, 0) for a, c in ((12.2, 143.8), (-143.8, -12.2))]
    vuoti += [scatola(S + 104, ALTO_TESTA + 10, y - 13, y + 13, *z, 0) for y in SUPPORTI_CAMME for z in ((-48, -32.4), (32.4, 48))]
    vuoti += [cil(CAMME, DX, -169, 200, QC["diametro_supporti"] / 2 + 0.03, 64, 0.1), cil(CAMME, DX, 168.1, 190, 20, 64, 0.1)]
    vuoti += [cil(P(SEDE_VITE_TESTA, y, z), SU, 0, 100, 10.6, 48, 0.1) for y, z in VITI_TESTA] + [cil(P(S - 5, y, z), SU, 0, 100, 4.75, 32, 0.1) for y, z in VITI_TESTA]
    for y in CILINDRI:
        vuoti.append(piano(LineString([(0, y - 10), (0, y + 10)]).buffer(q["larghezza_camera"] / 2, 32), S - 5, S + q["profondita_camera"], 0))
        vuoti += [cil(P(S - 5, y, z), SU, 0, 17, 3.5, 24, 0.1) for z in (-46.0, 46.0)]
    sedi_, guide = [], []
    for i, t, y in VALVOLE:
        v = QVA if t == "a" else QVS
        r, f = v["diametro_testa"] / 2, S + CIMA_ASP - v["lunghezza"]
        vuoti += [cil(P(f, y, 0), SU, 0, 7.6, r + 1.72, 64, 0.1), cil(P(S + 66, y, 0), SU, 0, 60, QP["diametro"] / 2 + 0.015, 64, 0.1), cil(P(S + 20, y, 0), SU, 0, 55, 5.5, 32, 0.1)]
        vuoti.append(condotto(y, (q["diametro_condotto_aspirazione"] if t == "a" else q["diametro_condotto_scarico"]) / 2, 1 if t == "a" else -1))
        sedi_.append(giro([(r + 0.03, 1.18), (r + 1.70, 1.18), (r + 1.70, 7.5), (r - 3, 7.5), (r - 3, 4.23)], P(f, y, 0), SU, 64))
        guide.append(giro([(v["diametro_stelo"] / 2 + 0.02, 0), (4.5, 0), (5.49, 2), (5.49, 38), (v["diametro_stelo"] / 2 + 0.02, 38)], P(S + 36, y, 0), SU, 32))
    for i in range(4):
        sede = candela(i) + CANDELA_VERSO * 19
        vuoti += [filettato("candela", sede, CANDELA_VERSO, -1, 24, 1), cil(sede, CANDELA_VERSO, 0, 90, 10.8, 48, 0.1)]
    vuoti += [filettato("vite_camme", P(SEDE_VITE_CAMME, y, z), SU, 10, 41, 2) for y in SUPPORTI_CAMME for z in (-25.0, 25.0)]
    vuoti += [passante(P(ALTO_TESTA + 8, y, z), SU, 3.05, 5, 26) for z, y in VITI_COPERCHIO]
    vuoti += [passante(P(u, y, 75), IND, 4.05, 5, 24) for u, y in VITI_ASPIRAZIONE] + [passante(P(VITI_CARTER[0][0], VITI_CARTER[0][2], VITI_CARTER[0][1]), DX, 3.05, 5, 23)]
    vuoti += [cil(P(u, y, -m - 2), IND, 0, 14, 3.96, 32, 0.1) for u, y in DADI_COLLETTORE]
    vuoti += [cil(P(S + 32, 0, 30), SX, 160, 190, 13, 48, 0.1)]
    if variante != "nuova":
        crepa = [(-15, -1.5), (-9, 0.6), (-3, -0.9), (3, 0.8), (9, -0.6), (15, 1.4)]
        for y in CILINDRI[:2]:
            vuoti.append(piano(LineString([(d * 0.9, y + a) for a, d in crepa]).buffer(0.35), S + 5, S + q["profondita_camera"] + 1.4, 0))
    meno(o, vuoti)
    fora_olio(o, ID, corona_olio(S - 5, S + 50))
    perni = [prigioniero(P(u, y, -73), AV, 4.0, 1.25, 11, 21) for u, y in DADI_COLLETTORE]
    camera = lambda c, n: S + 0.5 < c[0] < S + 11 and abs(c[2]) < 24.3 and min(abs(c[1] - y) for y in CILINDRI) < 35  # noqa: E731
    piani = lambda c, n: c[0] < S + 0.05 or c[0] > ALTO_TESTA - 0.05 or (abs(n[1]) < 0.2 and c[0] > S + 60 and abs(math.hypot(c[0] - ASSE_CAMME, c[2]) - QC["diametro_supporti"] / 2) < 0.1)  # noqa: E731
    dipingi(o, "alluminio", GETTO, ("camere", ((0.34, 0.31, 0.28), 0.7, 0.65), camera), ("piani", ((0.68, 0.69, 0.70), 1.0, 0.25), piani))
    return pezzo(ID, [(o,), (unisci(sedi_, "s"), "sedi", LAVORATO), (unisci(guide, "g"), "guide", BRONZO), (unisci(perni, "p"), "prigionieri", ACCIAIO_SCURO)])


if __name__ == "__main__":
    genera(ID, crea)
