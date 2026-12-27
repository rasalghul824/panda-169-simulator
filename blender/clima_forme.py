"""Forme dei pezzi del climatizzatore: una funzione per pezzo, usata da blender/parti/<id>.py. Coordinate e punti comuni in blender/clima.py."""
import math

import clima as C
from auto import finito as _finito
from clima import (A, ACCIAIO_SCURO, ALLUMINIO, ALT, ASPIRA, AV, BLOCCHETTO, BOCCA_GAS, BOCCA_LIQ, CH, CK, CL, CND, COMP, CS, DADO_VALV, DX, FORO_N86, ENTRA_C, ESCE_C, EVA, FILTRO, FASE, GETTO, GIOCO, GIU, GOMMA, GREZZO, IND, MANDATA, MM, NERO,
                   ORECCHI_A, ORECCHI_C, ORECCHIO, OSSIDATO, OTTONE, PIASTRA, PLASTICA, PRESA_HP, PRESA_LP, QC, QD, QE, QF, QP, QV, R_COLL, R_CORPO, SENSORE, SPINA_C, SP_FL, STAZIONE, SU, SU_ATTACCHI, SX, TEND, TERMOSTATO, TERRA, VALV,
                   VERDE_OR, VITE_ASPIRA, VITE_MANDATA, VITI_COND, VITI_CONDENSA, VITI_FILTRO, VITI_STAFFA, VITI_VALV, VX, VY, VZ, Y_COLL, Y_DIETRO, Y_FACCIA, Y_FONDO, Y_MEZZO, Y_NASO, YB, Z_BLOCCO, Z_PIEDE, LineString, Point, Vector, asta, b, blocco,
                   box, cil, dipingi, femmina, fondi, giro, gole, lunghezza, meno, morbida, piastra, posa, quote, rubinetto, scatola, somma, sottrai, strada, su_asse, tornito, tubo, tubo_clima, unary_union)
from motore import MEZZO_SERVIZI, Matrix, anello, fetta, parete, percorso, anello_chiuso, prigioniero  # noqa: F401
from comune import materiale, rifinisci, unisci, vesti  # noqa: F401

ZINCATO = ((0.68, 0.66, 0.58), 1.0, 0.35)
RUGGINE = ((0.30, 0.16, 0.08), 0.4, 0.9)
ROSSO, BLU = ((0.60, 0.02, 0.02), 0.0, 0.35), ((0.02, 0.10, 0.55), 0.0, 0.35)
GIALLO = ((0.80, 0.55, 0.03), 0.0, 0.5)
BIANCO = ((0.85, 0.85, 0.82), 0.0, 0.5)
O = Vector((CK.x, 0.0, CK.z))       # origine dei profili lungo l'asse del compressore: la quota lungo l'asse e' la y


def finito(nome, voci, angolo=35):
    """Come auto.finito, ma pezzi con lo stesso nome di materiale ne usano uno solo."""
    mat = {}
    for _, n, c in voci:
        if n not in mat:
            mat[n] = c if hasattr(c, "node_tree") else materiale(n, *c)
    return _finito(nome, [(o, n, mat[n]) for o, n, _ in voci], angolo)


def filettata(vite, p, verso, da=1.0, fondo=2.0):
    """Utensile: foro filettato in fase con la vite che ha il sotto-testa in p e la testa verso `verso`."""
    q = quote(vite)
    return posa(femmina(q["diametro_filetto"] / 2 + 0.05, q["passo_filetto"], -q["lunghezza"] - fondo, -da, -q["lunghezza"] + FASE), b(p), b(verso).to_track_quat("Z", "Y"))


def foro(p, verso, r, n=60.0, m=None):
    return asta(p - verso * n, p + verso * (n if m is None else m), r, 32, 0.1)


# === Compressore ========================================================================================================
def _spirale(gira, y0, y1, centro, spesso=2.8):
    a = QC["orbita"] / math.pi + spesso / math.pi + 0.06
    p = [(centro[0] + a * t * math.cos(t + gira), centro[1] + a * t * math.sin(t + gira)) for t in (3.2 + 0.12 * k for k in range(int((15.6 - 3.2) / 0.12)))]
    return fetta(LineString(p).buffer(spesso / 2, 6), y0, y1, 0.2)


def compressore_clima(variante="nuovo"):
    r = R_CORPO
    davanti = giro([(8.4, Y_MEZZO + 0.05), (r - 2, Y_MEZZO + 0.05), (r, Y_MEZZO + 3), (r, Y_FACCIA - 14), (r - 6, Y_FACCIA - 5), (r - 14, Y_FACCIA), (17.5, Y_FACCIA), (17.5, -282.95), (16.5, -282.95), (16.5, -281.25), (17.5, -281.25), (17.5, -279.8), (16.8, -279.0), (8.4, -279.0)], O, DX, 96)
    meno(davanti, [giro([(0, Y_MEZZO - 5), (r - 8, Y_MEZZO - 5), (r - 8, Y_FACCIA - 18), (r - 18, Y_FACCIA - 8), (0, Y_FACCIA - 8)], O, DX, 72)])
    mezzo = giro([(r - 7, Y_DIETRO + 0.05), (r - 2, Y_DIETRO + 0.05), (r, Y_DIETRO + 3), (r, Y_MEZZO - 3), (r - 2, Y_MEZZO - 0.0), (r - 7, Y_MEZZO - 0.0)], O, DX, 96)
    dietro = giro([(0, Y_FONDO + 6), (r - 22, Y_FONDO), (r - 10, Y_FONDO + 2), (r - 1, Y_FONDO + 10), (r, Y_DIETRO - 3), (r - 2, Y_DIETRO), (0, Y_DIETRO)], O, DX, 96)
    meno(dietro, [giro([(0, Y_FONDO + 12), (r - 24, Y_FONDO + 8), (r - 10, Y_FONDO + 14), (r - 9, Y_DIETRO + 5), (0, Y_DIETRO + 5)], O, DX, 72)])
    # Nervature del getto, lungo l'asse
    for k in range(12):
        g = math.radians(15 + 30 * k)
        e = (math.cos(g), math.sin(g))
        for o, y0, y1 in ((davanti, Y_MEZZO + 6, Y_FACCIA - 16), (dietro, Y_FONDO + 14, Y_DIETRO - 5)):
            fondi(o, fetta(LineString([(COMP[0] + e[0] * (r - 4), COMP[1] + e[1] * (r - 4)), (COMP[0] + e[0] * (r + 2.2), COMP[1] + e[1] * (r + 2.2))]).buffer(1.6, 4), y0, y1, 0.4))
    # Orecchi per la staffa: sul taglio tra le prime due casse
    for p in ORECCHI_C:
        s = LineString([p, (COMP[0] + (p[0] - COMP[0]) * 0.6, COMP[1] + (p[1] - COMP[1]) * 0.6)]).buffer(12, 16).difference(Point(*COMP).buffer(r - 6.5, 32))
        fondi(mezzo, fetta(s, PIASTRA[0] - ORECCHIO, Y_MEZZO - 0.0, 0.8))
        fondi(davanti, fetta(s, Y_MEZZO + 0.05, PIASTRA[0] - 0.05, 0.8))
    # Attacchi dei tubi: torretta con le due bocche e i fori delle viti
    su0 = COMP[0] + r - 12
    torre = scatola(su0, SU_ATTACCHI - 0.05, MANDATA.y - 14, MANDATA.y + 13, MANDATA.z - 14, VITE_MANDATA.z + 8, 2.5)
    fondi(mezzo, meno(torre, [asta(O + DX * (MANDATA.y - 40), O + DX * (MANDATA.y + 40), r - 6.5, 72, 0)]))
    torre = scatola(su0, SU_ATTACCHI - 0.05, ASPIRA.y - 15, Y_DIETRO - 0.0, ASPIRA.z - 16, VITE_ASPIRA.z + 8, 2.0)
    fondi(dietro, meno(torre, [asta(O + DX * (Y_FONDO + 10), O + DX * (Y_DIETRO + 5), r - 6.5, 72, 0)]))
    meno(mezzo, [foro(MANDATA, SU, QC["bocca_mandata"] / 2 + 0.05, 34.0, 10.0), filettata("vite_clima_m6", VITE_MANDATA + SU * (BLOCCHETTO + GIOCO), SU)] + [foro(A(p[0], -345, p[1]), DX, 5.3) for p in ORECCHI_C])
    meno(davanti, [foro(A(p[0], -345, p[1]), DX, 5.3) for p in ORECCHI_C])
    meno(dietro, [foro(ASPIRA, SU, QC["bocca_aspirazione"] / 2 + 0.05, 34.0, 10.0), filettata("vite_clima_m6", VITE_ASPIRA + SU * (BLOCCHETTO + GIOCO), SU)])
    # Viti delle casse
    viti = []
    for k in range(5):
        g = math.radians(40 + 72 * k)
        c = A(COMP[0] + (r - 6) * math.cos(g), 0, COMP[1] + (r - 6) * math.sin(g))
        fondi(dietro, asta(c + DX * (Y_FONDO + 8), c + DX * (Y_DIETRO - 1), 7.0, 32, 0.6))
        sottrai(dietro, asta(c + DX * (Y_FONDO - 4), c + DX * (Y_FONDO + 8.0), 6.6, 32, 0.1))
        viti.append(cil(c, DX, Y_FONDO + 0.5, Y_FONDO + 7.95, 5.6, 6, 0.6))
    # Interno: due spirali e l'albero col perno fuori centro
    e = QC["orbita"]
    fissa = giro([(5.5, Y_DIETRO + 0.1), (r - 7.1, Y_DIETRO + 0.1), (r - 7.1, Y_DIETRO + 8), (5.5, Y_DIETRO + 8)], O, DX, 72)
    fondi(fissa, _spirale(0.0, Y_DIETRO + 7, Y_DIETRO + 33, COMP))
    cm = (COMP[0] + e, COMP[1])
    om = Vector((-cm[0], 0, cm[1]))
    mobile = giro([(0, Y_DIETRO + 33.3), (40.5, Y_DIETRO + 33.3), (40.5, Y_DIETRO + 40), (12, Y_DIETRO + 40), (12, Y_DIETRO + 56), (8.1, Y_DIETRO + 56), (8.1, Y_DIETRO + 42), (0, Y_DIETRO + 42)], om, DX, 72)
    fondi(mobile, _spirale(math.pi, Y_DIETRO + 8.3, Y_DIETRO + 34, cm))
    albero = giro([(0, Y_DIETRO + 57), (20, Y_DIETRO + 57), (20, Y_DIETRO + 66), (8.0, Y_DIETRO + 66), (8.0, -274.5), (7.5, -274.0), (0, -274.0)], O, DX, 48)
    fondi(albero, asta(om + DX * (Y_DIETRO + 43), om + DX * (Y_DIETRO + 58), 7.9, 40, 0.4))
    meno(albero, [filettata("vite_piattello_clima", A(COMP[0], Y_NASO, COMP[1]), DX, 3.0), foro(A(COMP[0], Y_NASO, COMP[1]), DX, 3.05, 3.6, 5)])
    targa = fetta(Point(*COMP).buffer(r + 0.45, 48).difference(Point(*COMP).buffer(r + 0.05, 48)).intersection(box(COMP[0] - 34, COMP[1] + 10, COMP[0] + 24, COMP[1] + 90)), Y_DIETRO + 12, Y_MEZZO - 14, 0)
    grippato = variante != "nuovo"
    cassa = GETTO if not grippato else ((0.30, 0.28, 0.25), 0.6, 0.8)
    lucido = ALLUMINIO if not grippato else ((0.25, 0.22, 0.20), 0.6, 0.9)
    return finito("compressore_clima", [(davanti, "cassa_davanti", cassa), (mezzo, "cassa_mezzo", cassa), (dietro, "cassa_dietro", cassa), (somma(viti), "viti", ZINCATO), (fissa, "spirale_fissa", lucido), (mobile, "spirale_mobile", lucido),
                                         (albero, "albero", ACCIAIO_SCURO), (targa, "etichetta", BIANCO)])


def puleggia_clima(variante="nuova"):
    r, y1 = QP["diametro"] / 2, -281.0
    y0 = y1 - QP["larghezza"]
    o = giro([(26.02, y0 + 1), (27.4, y0 + 1), (27.4, y1 - 5), (44.6, y1 - 5), (44.6, y0), (r, y0), (r, YB - 8.9), *[(a, y) for a, y in gole(r, 5, YB)], (r, YB + 8.9), (r, y1), (26.02, y1)], O, DX, 128)
    for rr, n, m in ((31.5, 3, 22), (40.5, 6, 20)):        # fessure che costringono il campo magnetico a passare nel piattello
        for k in range(n):
            a0 = 2 * math.pi * k / n
            arco = LineString([(COMP[0] + rr * math.cos(a0 + t * (2 * math.pi / n - m / 60)), COMP[1] + rr * math.sin(a0 + t * (2 * math.pi / n - m / 60))) for t in (i / 16 for i in range(17))]).buffer(1.1, 6)
            sottrai(o, fetta(arco, y1 - 8, y1 + 3, 0))
    cus = giro([(17.52, y1 - 21.9), (26.0, y1 - 21.9), (26.0, y1 - 2), (23.8, y1 - 2), (23.6, y1 - 3), (19.9, y1 - 3), (19.7, y1 - 2), (17.52, y1 - 2)], O, DX, 72)
    male = variante != "nuova"
    if male:
        o.data.transform(Matrix.Translation((0, 0, 0.0002)))
    return finito("puleggia_clima", [(o, "acciaio", ACCIAIO_SCURO), (cus, "cuscinetto", ZINCATO if not male else RUGGINE)])


def bobina_clima(variante="nuova"):
    r, t = quote("bobina_clima")["diametro"] / 2, quote("bobina_clima")["spessore"]
    y0 = Y_FACCIA + 0.05
    guscio = giro([(28.6, y0), (r, y0), (r, y0 + t), (r - 1.6, y0 + t), (r - 1.6, y0 + 3), (30.2, y0 + 3), (30.2, y0 + t), (28.6, y0 + t)], O, DX, 96)
    resina = giro([(30.25, y0 + 3.05), (r - 1.65, y0 + 3.05), (r - 1.65, y0 + t - 0.6), (30.25, y0 + t - 0.6)], O, DX, 96)
    a = A(COMP[0] + 33.0, y0 - 0.1, COMP[1] - 40.0)
    capo = A(COMP[0] + 46.0, Y_FACCIA + 1.8, COMP[1] + 34.0)
    fili = somma([tubo(morbida([capo + IND * d, capo + SU * 18 + IND * d, SPINA_C + DX * 11.1 + SU * 6 + IND * d], 6, 2), 1.3, 12) for d in (-1.6, 1.6)])
    uscita = scatola(COMP[0] + 26, COMP[0] + 45.9, y0 + 0.1, y0 + 3.5, COMP[1] + 28, COMP[1] + 40, 0.8)
    meno(uscita, [asta(O + DX * (y0 - 3), O + DX * (y0 + 30), r + 0.1, 72, 0)])
    spina = scatola(SPINA_C.x * -1, SPINA_C.x * -1 + 13, SPINA_C.y - 18, SPINA_C.y + 11, SPINA_C.z - 9, SPINA_C.z + 9, 1.5)
    meno(spina, [scatola(SPINA_C.x * -1 + 2, SPINA_C.x * -1 + 11, SPINA_C.y - 22, SPINA_C.y - 6, SPINA_C.z - 7, SPINA_C.z + 7, 0.5)])
    meno(spina, [asta(SPINA_C + DX * 2 + SU * 6 + IND * d, SPINA_C + DX * 14 + SU * 6 + IND * d, 1.4, 16, 0) for d in (-1.6, 1.6)])
    for v in (-1, 1):
        fondi(spina, scatola(SPINA_C.x * -1 + 5, SPINA_C.x * -1 + 8, SPINA_C.y - 16, SPINA_C.y - 5, SPINA_C.z + v * 3.5 - 1.2, SPINA_C.z + v * 3.5 + 1.2, 0))
    del a
    bruciata = variante != "nuova"
    return finito("bobina_clima", [(guscio, "acciaio", ZINCATO), (resina, "resina", ((0.05, 0.05, 0.06), 0.0, 0.4) if not bruciata else ((0.10, 0.06, 0.04), 0.0, 0.95)), (uscita, "guida", NERO), (fili, "fili", ((0.20, 0.10, 0.04), 0.0, 0.5)), (spina, "spina", NERO)])


def seeger_clima(variante="nuovo"):
    s = Point(*COMP).buffer(21.0, 48).difference(Point(*COMP).buffer(16.55, 48))
    s = s.difference(box(COMP[0] - 40, COMP[1] - 2.2, COMP[0], COMP[1] + 2.2))
    for v in (-1, 1):
        s = unary_union([s, Point(COMP[0] - 19.6, COMP[1] + v * 5.0).buffer(2.4)]).difference(Point(COMP[0] - 19.6, COMP[1] + v * 5.0).buffer(1.1))
    return finito("seeger_clima", [(fetta(s, -282.9, -281.3, 0.15), "acciaio", ACCIAIO_SCURO)])


def piattello_clima(variante="nuovo"):
    r, y = quote("piattello_clima")["diametro"] / 2, -281.0 + QP["traferro"]
    t = quote("piattello_clima")["spessore"]
    disco = giro([(22.5, y), (r, y), (r, y + t - 0.5), (r - 0.5, y + t), (22.5, y + t)], O, DX, 96)
    for k in range(3):
        a0 = 2 * math.pi * k / 3 + 0.2
        arco = LineString([(COMP[0] + 36 * math.cos(a0 + u * 1.8), COMP[1] + 36 * math.sin(a0 + u * 1.8)) for u in (i / 16 for i in range(17))]).buffer(1.2, 6)
        sottrai(disco, fetta(arco, y - 3, y + 9, 0))
    yl = y + t + 0.05
    molla = unary_union([Point(*COMP).buffer(15, 32)] + [LineString([COMP, C._ang(COMP, 41, 120 * k + 90)]).buffer(6.5, 12) for k in range(3)]).difference(Point(*COMP).buffer(9.6, 32))
    molla = fetta(molla, yl, yl + 0.9, 0.1)
    mozzo = giro([(8.05, -278.8), (9.55, -278.8), (9.55, -273.0), (15, -273.0), (15, Y_NASO - 0.05), (3.3, Y_NASO - 0.05), (3.3, -273.9), (8.05, -273.9)], O, DX, 48)
    chiodi = [cil(A(*[C._ang(COMP, 41, 120 * k + 90)[0], 0, C._ang(COMP, 41, 120 * k + 90)[1]]), DX, yl + 0.95, yl + 2.6, 4.0, 24, 0.6) for k in range(3)]
    male = variante != "nuovo"
    return finito("piattello_clima", [(disco, "disco", ZINCATO if not male else ((0.16, 0.17, 0.26), 0.9, 0.4)), (molla, "molla", ACCIAIO_SCURO), (mozzo, "mozzo", ACCIAIO_SCURO), (somma(chiodi), "chiodi", ZINCATO)])


# === Staffa, tenditore, cinghia, puleggia motore, alternatore ===========================================================
def staffa_clima(variante="nuova"):
    y0, y1 = PIASTRA
    nodo = lambda *p: LineString(p).buffer(13, 16)  # noqa: E731
    base = (150.0, Z_PIEDE - 2)
    c, a = ORECCHI_C, ORECCHI_A
    s = unary_union([nodo(c[0], c[1]), nodo(c[1], c[2]), nodo(c[1], TEND), nodo(c[2], a[0]), nodo(TEND, a[0]), nodo(a[0], a[1]), nodo(TEND, base), nodo(a[1], base), Point(*TEND).buffer(24)])
    s = s.difference(Point(*COMP).buffer(R_CORPO + 4.0, 48)).difference(Point(*ALT).buffer(33, 48)).buffer(-1.5).buffer(1.5)
    s = max(s.geoms, key=lambda g: g.area) if hasattr(s, "geoms") else s
    o = fetta(s, y0, y1, 1.2)
    su0, su1 = VITI_STAFFA[0][0] - 11, VITI_STAFFA[-1][0] + 9
    piede = scatola(su0, su1, -438.0, -376.0, Z_BLOCCO, Z_PIEDE, 1.0)
    fondi(piede, scatola(su0, su1, -377.0, y0 + 4, Z_PIEDE - 9, Z_PIEDE, 1.0))
    for su in (su0 + 3.5, su1 - 3.5):                # costole tra piede e piastra
        fondi(piede, piastra([(y0 + 2, Z_PIEDE - 2), (-372, Z_PIEDE - 2), (y0 + 2, Z_PIEDE + 9)], A(su + 2.5, 0, 0), DX, IND, 5.0, 0.4))
    fondi(o, piede)
    buchi = [filettata("vite_clima_m10", A(p[0], y0 - ORECCHIO - GIOCO, p[1]), SX, 28.0) for p in c + a]
    buchi += [foro(A(su, y, Z_PIEDE), IND, 5.3) for su, y in VITI_STAFFA] + [asta(A(TEND[0], y0 - 5, TEND[1]), A(TEND[0], y1 + 5, TEND[1]), 6.0, 32, 0.1)]
    return finito("staffa_clima", [(meno(o, buchi), "alluminio", GETTO)])


def tenditore_clima(variante="nuovo"):
    q = quote("tenditore_clima")
    r, h = q["diametro"] / 2, q["larghezza"] / 2
    T, y1 = A(TEND[0], 0, TEND[1]), PIASTRA[1]
    corpo = giro([(0, y1 + 0.05), (20, y1 + 0.05), (22, y1 + 2), (22, y1 + 5.5), (13, y1 + 6.5), (9.05, y1 + 6.5), (9.05, YB + h - 4), (0, YB + h - 4)], T, DX, 64)
    fondi(corpo, asta(T + DX * (PIASTRA[0] - 6), T + DX * (y1 + 1), 5.9, 32, 0.4))
    rullo = giro([(17.05, YB - h + 1), (r, YB - h + 1), *gole(r, 5, YB), (r, YB + h), (r - 3, YB + h), (r - 3, YB + h - 6), (19, YB + h - 6), (17.05, YB + h - 4.5)], T, DX, 96)
    for k in range(18):
        g = 2 * math.pi * k / 18
        fondi(rullo, asta(T + DX * (YB + h - 6.5) + SU * (r - 4.2) * math.cos(g) + IND * (r - 4.2) * math.sin(g), T + DX * (YB + h - 1.5) + SU * (r - 4.2) * math.cos(g) + IND * (r - 4.2) * math.sin(g), 1.4, 12, 0.2))
    cus = giro([(9.1, YB - 6), (17.0, YB - 6), (17.0, YB + 6), (15.5, YB + 6), (15.3, YB + 5), (11, YB + 5), (10.8, YB + 6), (9.1, YB + 6)], T, DX, 64)
    vite = giro([(0, YB + h - 3.95), (13, YB + h - 3.95), (13, YB + h - 2), (0, YB + h - 2)], T, DX, 48)
    fondi(vite, cil(T, DX, YB + h - 3, YB + h + 5, 8.6, 6, 0.8))
    male = variante != "nuovo"
    return finito("tenditore_clima", [(corpo, "corpo", GETTO), (rullo, "rullo", NERO), (cus, "cuscinetto", ZINCATO if not male else RUGGINE), (vite, "vite", ZINCATO)])


def _nell_auto(o):
    o.data.transform(Matrix.Translation(b(C.MOTORE) * MM))
    return o


def cinghia_clima(variante="nuova"):
    q = quote("cinghia_clima")
    m, n, yb = q["larghezza"] / 2, int(q["nervature"]), YB - C.MOTORE.y
    sez = []
    for k in range(n):
        c = (k - (n - 1) / 2) * 3.56
        sez += [(c - 1.35, 0.05), (c - 0.3, -2.6), (c + 0.3, -2.6), (c + 1.35, 0.05)]
    sez = [(-m, 0.05), *sez, (m, 0.05), (m, q["spessore"] - 2.6), (-m, q["spessore"] - 2.6)]
    o = anello_chiuso("cinghia_clima", [[(u + a * d, yb + y, z + c * d) for y, d in sez] for u, z, a, c in percorso(C.RUOTE, 4.0)])
    if variante != "nuova":            # crepe: tagli attraverso le nervature
        l = percorso(C.RUOTE, 4.0)
        for i in range(0, len(l), 9):
            u, z, a, c = l[i]
            t = Vector((-(-c), 0, a))
            sottrai(o, piastra([(-0.35, -m - 1), (0.35, -m - 1), (0.35, m + 1), (-0.35, m + 1)], Vector((-(u - a * 2.7), yb, z - c * 2.7)), t, DX, 1.9, 0) if False else asta(Vector((-(u - a * 2.75), yb - m - 1, z - c * 2.75)), Vector((-(u - a * 2.75), yb + m + 1, z - c * 2.75)), 0.8, 8, 0))
    vesti(o, materiale("gomma", *(GOMMA if variante == "nuova" else ((0.085, 0.075, 0.065), 0.0, 0.95))))
    rifinisci(o, 35)
    return _nell_auto(o)


def puleggia_motore_clima(variante="nuova"):
    import puleggia_albero_motore as M
    M.ID, M.MEZZO_SERVIZI = "puleggia_motore_clima", YB - C.MOTORE.y - 0.5 * 3.56
    return _nell_auto(M.crea("nuova"))


def alternatore_clima(variante="nuovo"):
    q = quote("alternatore_clima")
    r, y1 = q["diametro_corpo"] / 2, PIASTRA[0] - 2.0
    y0 = y1 - q["lunghezza_corpo"]
    L = A(ALT[0], 0, ALT[1])
    corpo = giro([(0, y0), (r - 12, y0), (r - 2, y0 + 8), (r, y0 + 14), (r, y1 - 14), (r - 2, y1 - 8), (r - 12, y1), (26, y1), (24, y1 + 14), (0, y1 + 14)], L, DX, 96)
    for p in ORECCHI_A:
        s = LineString([p, (ALT[0] + (p[0] - ALT[0]) * 0.55, ALT[1] + (p[1] - ALT[1]) * 0.55)]).buffer(12, 16)
        fondi(corpo, fetta(s.difference(Point(*ALT).buffer(r - 12)), PIASTRA[0] - ORECCHIO, PIASTRA[0] - 0.05, 0.6))
    vuoti = [foro(A(p[0], -345, p[1]), DX, 5.3) for p in ORECCHI_A] + [cil(L, DX, y1 + 2, y1 + 40, 8.55, 48, 0.1)]
    for k in range(14):
        g = 2 * math.pi * (k + 0.5) / 14
        for y in (y0 - 5, y1 - 5):
            vuoti.append(cil(A(ALT[0] + (r - 25) * math.cos(g), 0, ALT[1] + (r - 25) * math.sin(g)), DX, y, y + 10, 4.6, 16, 0))
    meno(corpo, vuoti)
    lam = giro([(r - 6, y0 + 32), (r + 0.6, y0 + 32), (r + 0.6, y1 - 34), (r - 6, y1 - 34)], L, DX, 96)
    sottrai(corpo, giro([(r - 6.05, y0 + 31.95), (r + 3, y0 + 31.95), (r + 3, y1 - 33.95), (r - 6.05, y1 - 33.95)], L, DX, 96))
    rp = q["diametro_puleggia"] / 2
    pul = giro([(0, y1 + 3), (8.5, y1 + 3), (8.5, YB - 13), (16, YB - 12), (rp + 1.5, YB - 10.5), (rp, YB - 9.3), *gole(rp, 5, YB), (rp, YB + 9.3), (rp + 1.5, YB + 10.5), (12, YB + 10.5), (12, YB + 7), (0, YB + 7)], L, DX, 64)
    fondi(pul, cil(L, DX, YB + 6, YB + 15, 8, 6, 0.6))
    mors = somma([giro([(0, 0), (9, 0), (9, 6), (3.9, 7), (3.9, 18), (0, 18)], L + DX * (y0 - 0.02) + SU * 14 + IND * 16, SX, 32), scatola(ALT[0] - 34, ALT[0] - 8, y0 - 14, y0 - 0.02, ALT[1] - 14, ALT[1] + 14, 2), scatola(ALT[0] - 14, ALT[0] + 8, y0 - 5, y0 - 0.02, ALT[1] - 18, ALT[1] + 22, 1)])
    return finito("alternatore_clima", [(corpo, "alluminio", GETTO), (lam, "lamierini", ACCIAIO_SCURO), (pul, "puleggia", ACCIAIO_SCURO), (mors, "morsetti", PLASTICA)])


def supporto_motore_clima(variante="nuovo"):
    from motore import P, VITI_SUPPORTO, passante
    q = quote("supporto_motore_clima")
    r, s, K = q["diametro_gomma"] / 2, q["spessore_staffa"], (292.0, 222.0)      # (y, su): 72 mm piu' in alto che senza clima
    pia = unary_union([Point(y, u).buffer(12, 24) for u, y in VITI_SUPPORTO]).convex_hull.intersection(box(80, 60, 167.9, 260))
    br = unary_union([Point(150, 160).buffer(24), Point(190, 214).buffer(20.3)]).convex_hull.union(unary_union([Point(190, 214).buffer(20.3), Point(*K).buffer(29)]).convex_hull).simplify(0.05).difference(box(0, 0, 100.4, 400))
    br = br.difference(box(90, 196.0, 170.0, 400))
    o = parete(pia.union(br).buffer(-0.6).buffer(0.6).simplify(0.03), 63.05, 63.0 + s, 0.8)
    asse = P(K[1], K[0], 0)
    fondi(o, cil(asse, IND, 50, 90, r + 6, 64, 1.0))
    meno(o, [cil(asse, IND, 40, 100, r + 0.03, 64, 0.1)] + [passante(P(u, y, 75), IND, 4.3, -10, 30) for u, y in VITI_SUPPORTO] + [cil(P(u, y, 75), IND, 0, 30, 9.5, 32, 0.1) for u, y in VITI_SUPPORTO])
    gomma = cil(asse, IND, 51, 89, r, 64, 1.5)
    meno(gomma, [cil(asse, IND, 40, 100, 11.03, 48, 0.1)] + [parete(Point(K[0] + 20.5 * v, K[1]).buffer(3).union(Point(K[0] + 19 * v, K[1] + 7).buffer(2)).convex_hull, 40, 100, 0) for v in (-1, 1)])
    return _nell_auto(finito("supporto_motore_clima", [(o, "alluminio", GETTO), (gomma, "gomma", GOMMA), (anello(asse, IND, 46, 94, 6.2, 11, 48), "nucleo", ACCIAIO_SCURO)]))


# === Davanti ============================================================================================================
def _con_radiatore():
    """Le funzioni del radiatore e della ventola senza clima, coi punti della versione col clima."""
    import raffreddamento as W
    q = quote("radiatore_clima")
    g = {"MASSA": Vector((C.MASSA.x, C.MASSA.y, W.MASSA.z)), "MEZZA_L": q["larghezza_massa"] / 2, "VENTOLA": A(150.0, C.VENTOLA_Y, 0)}
    g["Y_SX"], g["Y_DX"] = C.MASSA.y - g["MEZZA_L"] - W.LARGA / 2, C.MASSA.y + g["MEZZA_L"] + W.LARGA / 2
    h = lambda p, y: Vector((p.x, y, p.z))  # noqa: E731
    g["ENTRATA"], g["USCITA"], g["SPURGO"] = h(W.ENTRATA, g["Y_SX"]), h(W.USCITA, g["Y_DX"]), h(W.SPURGO, g["Y_SX"] + 7)
    g["PIOLI"] = [(h(p, g["Y_SX"] + (p.y - W.Y_SX) if abs(p.y - W.Y_SX) < 40 else g["Y_DX"] + (p.y - W.Y_DX)), v) for p, v in W.PIOLI]
    g["VITI_VENTOLA"] = [h(p, g["Y_SX"] + 8 if p.y < -700 else g["Y_DX"] - 8) for p in W.VITI_VENTOLA]
    f = g["Y_DX"] + W.LARGA / 2
    g["PRESA_VASCHETTA"], g["PRESA_SFIATO"] = h(W.PRESA_VASCHETTA, f), h(W.PRESA_SFIATO, f)
    return g


def _indietro(o):
    import raffreddamento as W
    o.data.transform(Matrix.Translation(b(IND * (C.MASSA.z - W.MASSA.z)) * MM))
    return o


def radiatore_clima(variante="nuovo"):
    import radiatore as M
    for k, v in _con_radiatore().items():
        if hasattr(M, k):
            setattr(M, k, v)
    M.ID = "radiatore_clima"
    return _indietro(M.crea("nuovo"))


def elettroventola_clima(variante="nuova"):
    import elettroventola as M
    for k, v in _con_radiatore().items():
        if hasattr(M, k):
            setattr(M, k, v)
    M.ID, M.R_VENTOLA = "elettroventola_clima", quote("elettroventola_clima")["diametro_ventola"] / 2
    M.MEZZA_H = 172.0
    return _indietro(M.crea("nuova" if variante == "nuova" else "bruciata"))


VAS = A(496.0, -168.0, 178.0)


def vaschetta_clima(variante="nuova"):
    q = quote("vaschetta_clima")
    a, c, h, s = q["lunghezza"] / 2, q["larghezza"] / 2, q["altezza"], q["spessore"]
    import bpy

    def uovo(d):
        o = tornito("uovo", [(0, -1), (0.55, -0.93), (0.83, -0.72), (0.97, -0.4), (1.0, -0.06), (1.0, 0.06), (0.97, 0.4), (0.83, 0.72), (0.55, 0.93), (0, 1)], 72)
        o.data.transform(Matrix.Diagonal((a - d, c - d, h / 2 - d, 1.0)))
        # Z del tornio in alto, X lungo z dell'auto
        o.data.transform(Matrix((b(IND), b(DX), b(SU))).transposed().to_4x4())
        o.data.transform(Matrix.Translation(b(VAS) * MM))
        return o
    fuori = uovo(0)
    fondi(fuori, giro([(0, h / 2 - 8), (24, h / 2 - 8), (24, h / 2 + 4), (0, h / 2 + 4)], VAS, SU, 48))
    fondi(fuori, asta(VAS + SU * -20 + DX * -(c - 6), VAS + SU * -20 + SX * (c + 22), 6, 32, 0.4))
    fondi(fuori, asta(VAS + GIU * 48 + AV * 40, VAS + GIU * 92 + AV * 40, 8, 32, 0.4))
    cintura = giro([(0, -1.2), (1, -1.2), (1, 1.2), (0, 1.2)], VAS, SU, 72) if False else None
    del cintura, bpy
    meno(fuori, [uovo(s), asta(VAS + SU * (h / 2 - 12), VAS + SU * (h / 2 + 8), 20, 48, 0.1), asta(VAS + GIU * 20 + SX * (c - 12), VAS + GIU * 20 + SX * (c + 30), 4, 24, 0.1), asta(VAS + GIU * 40 + AV * 40, VAS + GIU * 100 + AV * 40, 5.6, 24, 0.1)])
    acqua = uovo(s + 0.05)
    sottrai(acqua, scatola(-VAS.x - 4, -VAS.x + 200, VAS.y - 200, VAS.y + 200, VAS.z - 200, VAS.z + 200, 0))
    tappo = giro([(0, h / 2 + 4.1), (27, h / 2 + 4.1), (28, h / 2 + 6), (28, h / 2 + 20), (26, h / 2 + 23), (0, h / 2 + 23)], VAS, SU, 24)
    vecchia = variante != "nuova"
    return finito("vaschetta_clima", [(fuori, "plastica", ((0.80, 0.81, 0.78), 0.0, 0.4) if not vecchia else ((0.70, 0.55, 0.30), 0.0, 0.6)), (acqua, "liquido", ((0.55, 0.10, 0.12), 0.0, 0.1)), (tappo, "tappo", ((0.02, 0.07, 0.30), 0.0, 0.5))])


def condensatore_clima(variante="nuovo"):
    from radiatore import _lamelle
    n = round(QD["altezza"] / QD["passo_tubi"])
    p, su0 = QD["altezza"] / n, -CND.x - CH
    tubi, alette = [], []
    for k in range(n):
        su = su0 + p * (k + 0.5)
        tubi.append(blocco((-su, CND.y, CND.z), (0.95, CL + 3, CS / 2 - 0.4), 0.3))
    luci = [(su0 + 1.0, su0 + p / 2 - 0.96)] + [(su0 + p * (k + 0.5) + 0.96, su0 + p * (k + 1.5) - 0.96) for k in range(n - 1)] + [(su0 + p * (n - 0.5) + 0.96, su0 + 2 * CH - 1.0)]
    for u, v in luci:
        alette.append(blocco((-(u + v) / 2, CND.y, CND.z), ((v - u) / 2, CL - 2.2, CS / 2 - 0.6), 0))
    fianchi = [blocco((-(su0 + d), CND.y, CND.z), (0.5, CL, CS / 2), 0) for d in (0.5, 2 * CH - 0.5)]
    coll = [asta(A(su0 - 6, y, CND.z), A(su0 + 2 * CH + 6, y, CND.z), R_COLL, 40, 1.5) for y in Y_COLL]
    ferri = somma(tubi + fianchi + coll)
    # Blocchetti a destra: entrata sopra, uscita e sensore sotto
    blocchi = [scatola(-ENTRA_C.x - 30, -ENTRA_C.x + 13, Y_COLL[1] + 4, ENTRA_C.y - 0.05, CND.z - 11, CND.z + 9.8, 2.0), scatola(-ESCE_C.x - 36, -ESCE_C.x + 28, Y_COLL[1] + 4, ESCE_C.y - 0.05, CND.z - 11, CND.z + 9.8, 2.0)]
    for x in blocchi:
        fondi(ferri, x)
    # A sinistra il porta filtro, avvitato da sotto, e il ritorno alto
    fondi(ferri, scatola(14.0, 39.95, FILTRO.y - 14, Y_COLL[0] - 2, CND.z - 8, CND.z + 9.8, 2.0))
    # Orecchi in alto e piastrina per la fascetta del filtro
    for v in VITI_COND:
        fondi(ferri, scatola(-CND.x + CH - 0.6, -v.x + 12, v.y - 11, v.y + 11, CND.z - 6, CND.z + 6, 1.0))
    fondi(ferri, scatola(180.0, 212.0, Y_COLL[0] - 8.0, Y_COLL[0] + 14.0, CND.z - R_COLL - 1.4, CND.z - 5, 0.4))
    d_in, d_out = 15.4, 10.2
    vuoti = [foro(ENTRA_C, DX, d_in / 2 + 0.05, 18, 6), foro(ESCE_C, DX, d_out / 2 + 0.05, 18, 6), foro(SENSORE, DX, 4.1, 18, 6), foro(A(20.0, FILTRO.y, FILTRO.z), SU, 8.1, 4.0, 40)]
    vuoti += [foro(v, AV, 3.3) for v in VITI_COND] + [x for v in VITI_FILTRO for x in (filettata("vite_clima_m6", v, AV, 10.0), foro(v, AV, 3.05, 10.3, 5))]
    meno(ferri, vuoti)
    prig = [prigioniero(ENTRA_C + GIU * 20 + DX * (SP_FL + GIOCO), DX, 3.0, 1.0, 9.0, SP_FL + 9), prigioniero(ESCE_C + SU * 18 + DX * (SP_FL + GIOCO), DX, 3.0, 1.0, 9.0, SP_FL + 9)]
    for x, c in zip(prig, (ENTRA_C + GIU * 20, ESCE_C + SU * 18)):
        sottrai(ferri, foro(c, DX, 3.02, 9.05, 8))
    bucato = variante != "nuovo"
    nero = ((0.60, 0.61, 0.62), 1.0, 0.4) if not bucato else ((0.42, 0.40, 0.37), 0.8, 0.65)
    macchia = [("olio", materiale("olio", (0.10, 0.07, 0.03), 0.2, 0.2), lambda c, n_: (c[1] + 560) ** 2 + (c[0] - 170) ** 2 < 55 ** 2 and n_[2] < -0.5)] if bucato else []
    lam = _lamelle(bucato)
    dipingi(ferri, "alluminio", nero)
    for a in alette:
        dipingi(a, "alette", lam, *macchia)
    zinco = materiale("prigionieri", *ZINCATO)
    for x in prig:
        dipingi(x, "prigionieri", zinco)
    from clima import pezzo
    return pezzo("condensatore_clima", [(ferri,)] + [(a,) for a in alette] + [(x,) for x in prig])


def filtro_disidratatore(variante="nuovo"):
    r, h = QF["diametro"] / 2, QF["altezza"]
    F = Vector((0, FILTRO.y, FILTRO.z))
    s0 = -FILTRO.x
    o = giro([(0, s0 - 17), (6.8, s0 - 17), (6.8, s0 - 13), (8.0, s0 - 12), (8.0, s0), (r - 3, s0 + 0.05), (r, s0 + 3), (r, s0 + h - 22), (r - 1.5, s0 + h - 20), (r - 1.5, s0 + h - 17), (r, s0 + h - 15), (r, s0 + h - 11), (r - 4, s0 + h - 8), (0, s0 + h - 8)], F, SU, 72)
    fondi(o, cil(F, SU, s0 + h - 9, s0 + h, 9.8, 6, 0.8))
    meno(o, [giro([(0, s0 + 4), (r - 1.8, s0 + 4), (r - 1.8, s0 + h - 24), (0, s0 + h - 24)], F, SU, 48), giro([(0, s0 - 20), (3.5, s0 - 20), (3.5, s0 + 6), (0, s0 + 6)], F, SU, 24)])
    sacco = giro([(0, s0 + 22), (r - 2.6, s0 + 22), (r - 2.2, s0 + 30), (r - 2.2, s0 + h - 44), (r - 2.6, s0 + h - 36), (0, s0 + h - 36)], F, SU, 48)
    anelli = [giro([(6.85, s0 - 15.6), (8.05, s0 - 15.6), (8.05, s0 - 13.2), (6.85, s0 - 13.2)], F, SU, 40)]
    male = variante != "nuovo"
    return finito("filtro_disidratatore", [(o, "alluminio", ALLUMINIO if not male else OSSIDATO), (sacco, "granuli", ((0.75, 0.60, 0.38), 0.0, 0.9) if not male else ((0.35, 0.22, 0.12), 0.0, 0.9)), (anelli[0], "guarnizione", VERDE_OR)])


def staffa_filtro_clima(variante="nuova"):
    q = quote("staffa_filtro_clima")
    r, s, m = QF["diametro"] / 2 + 0.1, q["spessore"], q["larghezza"] / 2
    c = (FILTRO.y, FILTRO.z)
    z0 = CND.z - R_COLL - 1.45
    arco = [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in (math.radians(a) for a in range(-95, -345, -6))]
    linea = [(Y_COLL[0] + 12, z0 - s / 2), (c[0] + r + 1.5, z0 - s / 2), (c[0] + 6, c[1] - r - s / 2)] + [(c[0] + (x - c[0]) * (1 + s / 2 / r), c[1] + (y - c[1]) * (1 + s / 2 / r)) for x, y in arco]
    o = piastra(list(LineString(linea).buffer(s / 2, 4, cap_style=2, join_style=1).simplify(0.02).exterior.coords)[:-1], A(196.0 - m, 0, 0), DX, IND, 2 * m, 0.2) if False else None
    del o
    from shapely.geometry import Polygon
    sag = LineString(linea).buffer(s / 2, 4, cap_style=2, join_style=1).simplify(0.02)
    sag = Polygon(sag.exterior)
    o = piastra(list(sag.exterior.coords)[:-1], A(196.0 + (m if DX.cross(IND).dot(SU) < 0 else -m), 0, 0), DX, IND, 2 * m, 0.2)
    meno(o, [foro(v, AV, 3.3) for v in VITI_FILTRO])
    return finito("staffa_filtro_clima", [(o, "zinco", ZINCATO)])


def sensore_pressione_clima(variante="nuovo"):
    q = quote("sensore_pressione_clima")
    e = q["chiave"] / math.sqrt(3)
    o = giro([(0, -9), (4.0, -9), (4.0, 0.05), (8.6, 0.05), (8.6, 2)] + [(e - 0.6, 2), (0, 2)], SENSORE, DX, 40)
    fondi(o, cil(SENSORE, DX, 1.5, 12, e, 6, 0.6))
    fondi(o, asta(SENSORE + DX * 11, SENSORE + DX * 27, 9.6, 48, 0.8))
    spina = giro([(0, 27.05), (9.0, 27.05), (9.0, 32), (7.6, 33), (7.6, 48), (6.2, 48), (6.2, 36), (0, 36)], SENSORE, DX, 40)
    fondi(spina, blocco(SENSORE + DX * 41 + SU * 8.4, (1.6, 5, 2.4), 0.4))
    pin = [asta(SENSORE + DX * 36.05 + Vector((-3 * math.cos(a), 0, 3 * math.sin(a))), SENSORE + DX * 45 + Vector((-3 * math.cos(a), 0, 3 * math.sin(a))), 0.8, 12, 0.2) for a in (0, 2.09, 4.19)]
    return finito("sensore_pressione_clima", [(o, "corpo", OTTONE), (spina, "spina", NERO if variante == "nuovo" else ((0.10, 0.09, 0.07), 0.0, 0.9)), (somma(pin), "piedini", ZINCATO)])


# === Tubi ===============================================================================================================
def _flangia_su(centro, vite, presa, alto, r_tubo, r_bocca):
    """Blocchetto sul compressore: colletto che entra nella bocca, foro della vite, raccordo di servizio sopra."""
    pt = lambda p: (p.y, p.z)  # noqa: E731
    s = unary_union([Point(*pt(centro)).buffer(12.0, 24), Point(*pt(vite)).buffer(8.5, 24), Point(*pt(presa)).buffer(8.5, 24)]).convex_hull
    x, y = (DX, IND)
    v = x.cross(y)
    base = A(-centro.x + (alto if v.dot(SU) < 0 else 0.0), 0, 0)
    o = piastra(list(s.exterior.coords)[:-1], base, x, y, alto, 1.0)
    fondi(o, asta(centro + GIU * 8.0, centro + SU * 1.0, r_bocca - 0.15, 48, 0.4))
    sottrai(o, giro([(r_bocca - 2.1, -5.2), (r_bocca + 1, -5.2), (r_bocca + 1, -2.8), (r_bocca - 2.1, -2.8)], centro, SU, 48))
    fondi(o, rubinetto(presa, 8.0 if presa is PRESA_HP else 6.5, 24.0))
    return meno(o, [asta(centro + SU * 6, centro + SU * (alto + 6), r_tubo + 0.05, 40, 0.1), asta(centro + GIU * 12, centro + SU * 7, r_bocca - 2.8, 40, 0.1), foro(vite, SU, 3.3), asta(presa + GIU * 15.4, presa + SU * 16, 2.2, 24, 0.1), asta(presa + GIU * 14.3, Vector((presa.x, centro.y, centro.z)) + GIU * 14.3, 1.7, 24, 0.1)])


def _flangia_dx(centro, perno, r_tubo, r_bocca):
    """Flangia sul condensatore: si infila sul prigioniero, da destra."""
    pt = lambda p: (-p.x, p.z)  # noqa: E731
    s = unary_union([Point(*pt(centro)).buffer(11, 24), Point(*pt(perno)).buffer(8, 24)]).convex_hull
    o = fetta(s, centro.y, centro.y + SP_FL, 1.0)
    fondi(o, asta(centro + SX * 8.0, centro + DX * 1.0, r_bocca - 0.15, 48, 0.4))
    sottrai(o, giro([(r_bocca - 2.1, -5.1), (r_bocca + 1, -5.1), (r_bocca + 1, -2.9), (r_bocca - 2.1, -2.9)], centro, DX, 48))
    return meno(o, [asta(centro + DX * 2.5, centro + DX * (SP_FL + 6), r_tubo + 0.05, 40, 0.1), asta(centro + SX * 12, centro + DX * 3.5, r_bocca - 2.8, 40, 0.1), foro(perno, DX, 3.3)])


def _flangia_valvola(voci, dado):
    """Piastra sulla faccia davanti della valvola: porta uno o due tubi, un dado in mezzo."""
    zf = VALV.z - VZ
    s = unary_union([Point(p.y, -p.x).buffer(r + 4, 24) for p, r, _ in voci] + [Point(dado.y, -dado.x).buffer(8, 24)]).convex_hull
    o = parete(s, zf - 12.0, zf, 0.8)
    for p, r, rb in voci:
        c = Vector((p.x, p.y, zf))
        fondi(o, asta(c + IND * 8, c + AV * 1, rb - 0.15, 48, 0.4))
        sottrai(o, giro([(rb - 2.1, 2.9), (rb + 1, 2.9), (rb + 1, 5.1), (rb - 2.1, 5.1)], c, IND, 48))
        sottrai(o, asta(c + AV * 20, c + AV * 4, r + 0.05, 40, 0.1))
        sottrai(o, asta(c + AV * 5, c + IND * 12, rb - 2.8, 40, 0.1))
    return meno(o, [foro(dado, IND, 3.3)])


def _capo_valvola(v):
    return v


def tubo_mandata_clima(variante="nuovo"):
    r = C.R_CALDO
    p = tubo_clima("tubo_mandata_clima") + [(_flangia_su(MANDATA, VITE_MANDATA, PRESA_HP, BLOCCHETTO, r, QC["bocca_mandata"] / 2), "blocchi", GREZZO), (_flangia_dx(ENTRA_C, ENTRA_C + GIU * 20, r, 7.7), "blocchi", GREZZO)]
    if variante != "nuovo":
        p = [(o, "bussole", ((0.09, 0.07, 0.04), 0.3, 0.25)) if n == "bussole" else (o, n, c) for o, n, c in p]
    return finito("tubo_mandata_clima", p)


def tubo_aspirazione_clima(variante="nuovo"):
    p = tubo_clima("tubo_aspirazione_clima", variante != "nuovo") + [(_flangia_su(ASPIRA, VITE_ASPIRA, PRESA_LP, BLOCCHETTO, C.R_GAS, QC["bocca_aspirazione"] / 2), "blocchi", GREZZO), (_flangia_valvola([(BOCCA_GAS, C.R_GAS, QV["foro_gas"] / 2)], DADO_VALV), "blocchi", GREZZO)]
    return finito("tubo_aspirazione_clima", p)


def tubo_liquido_clima(variante="nuovo"):
    p = tubo_clima("tubo_liquido_clima") + [(_flangia_dx(ESCE_C, ESCE_C + SU * 18, C.R_LIQ, 5.1), "blocchi", GREZZO), (_collare_liquido(), "blocchi", GREZZO)]
    if variante != "nuovo":           # schiacciato dove gira attorno al duomo
        l = strada("tubo_liquido_clima")
        i = min(range(len(l)), key=lambda k: abs(l[k].z + 100.0))
        c = b(l[i]) * MM
        for v in p[0][0].data.vertices:
            d = abs(v.co.y - c.y) / 0.014
            if d < 1:
                v.co.x += (c.x - v.co.x) * 0.62 * (1 - d * d)
                v.co.z += (v.co.z - c.z) * 0.22 * (1 - d * d)
    return finito("tubo_liquido_clima", p)


def _collare_liquido():
    """Il tubo sottile entra nella valvola sotto la piastra dell'aspirazione, che lo tiene col suo spallamento."""
    zf = VALV.z - VZ
    c = Vector((BOCCA_LIQ.x, BOCCA_LIQ.y, zf))
    rb = QV["foro_liquido"] / 2
    o = giro([(C.R_LIQ + 0.05, -12), (rb + 2.6, -12), (rb + 2.6, -0.05), (rb - 0.15, -0.05), (rb - 0.15, 2.9), (rb - 2.1, 2.9), (rb - 2.1, 5.1), (rb - 0.15, 5.1), (rb - 0.15, 8), (2.4, 8), (2.4, -3.5), (C.R_LIQ + 0.05, -3.5)], c, IND, 40)
    return o


# === Abitacolo ==========================================================================================================
def valvola_espansione(variante="nuova"):
    o = blocco(VALV, (VX, VY, VZ), 1.0)
    gas, liq = Vector((BOCCA_GAS.x, BOCCA_GAS.y, VALV.z)), Vector((BOCCA_LIQ.x, BOCCA_LIQ.y, VALV.z))
    meno(o, [foro(gas, IND, QV["foro_gas"] / 2 + 0.05), asta(liq + AV * 30, liq + IND * 2, QV["foro_liquido"] / 2 + 0.05, 40, 0.1), asta(liq + IND * 6, liq + IND * 30, QV["foro_liquido_uscita"] / 2 + 0.05, 40, 0.1), asta(liq + IND * 0, liq + IND * 8, 2.0, 24, 0.1)])
    meno(o, [foro(Vector((v.x, v.y, VALV.z)), IND, 2.75) for v in VITI_VALV] + [foro(Vector((DADO_VALV.x, DADO_VALV.y - 0, VALV.z)), IND, 2.0, 0, 1)])
    top = VALV + SU * VX
    testa = giro([(0, 0.05), (11, 0.05), (11, 3), (17, 4.5), (18.5, 6), (18.5, 8), (16, 10.5), (6, 12), (3, 12), (2.2, 17), (0, 17)], top, SU, 64)
    fondo = giro([(0, 0.05), (8, 0.05), (8, 2.2), (6.5, 3), (0, 3)], VALV + GIU * VX, GIU, 6)
    # Prigioniero del dado: a lato del blocchetto, su un orecchio
    orec = scatola(-VALV.x + 3, -VALV.x + 25, VALV.y + VY - 1, DADO_VALV.y + 6, VALV.z - VZ, VALV.z - VZ + 14, 1.0)
    fondi(o, orec)
    prig = prigioniero(DADO_VALV + AV * GIOCO, AV, 3.0, 1.0, 9.0, 12 + 10)
    sottrai(o, asta(DADO_VALV + IND * 11.9, DADO_VALV + IND * 22.1, 3.02, 24, 0))
    male = variante != "nuova"
    return finito("valvola_espansione", [(o, "alluminio", GREZZO), (testa, "testa", ZINCATO), (fondo, "registro", OTTONE), (prig, "prigioniero", ZINCATO)] + ([(_brina(o), "brina", ((0.90, 0.94, 0.97), 0.0, 0.8))] if male else []))


def _macchia(r, a, seme, punte=16, storta=0.35):
    """Contorno irregolare, largo circa r per a: polvere impastata, ghiaccio."""
    from shapely.geometry import Polygon
    pts = []
    for k in range(punte):
        t = 2 * math.pi * k / punte
        d = 1.0 - storta * seme.random()
        pts.append((r * d * math.cos(t), a * d * math.sin(t)))
    g = Polygon(pts).buffer(min(r, a) * 0.12).buffer(-min(r, a) * 0.12)
    return list((g if g.geom_type == "Polygon" else Polygon(pts)).simplify(0.05).exterior.coords)[:-1]


def _foglia(l, seme):
    """Foglia secca: punta, pancia, bordo a denti e picciolo."""
    from shapely.geometry import LineString, Polygon
    largo = l * (0.22 + 0.14 * seme.random())
    n = 14
    su = [(l * (k / n - 0.5), largo * math.sin(math.pi * (k / n) ** 0.8) * (1.0 if k % 2 else 0.86)) for k in range(n + 1)]
    piega = (seme.random() - 0.5) * 0.5 * l
    storta = lambda u, v: (u, v + piega * (1 - (2 * u / l) ** 2) * 0.35)  # noqa: E731
    pancia = Polygon([storta(*q) for q in su] + [storta(u, -v * 0.9) for u, v in su[::-1][1:-1]]).buffer(0.15)
    gambo = LineString([storta(-l * 0.45, 0), (-l * 0.62, piega * 0.1), (-l * 0.78, -piega * 0.2)]).buffer(0.45)
    return list(pancia.union(gambo).simplify(0.04).exterior.coords)[:-1]


def _sparse(sagome, z, spesso):
    """Sagome piane appoggiate davanti al piano z, ognuna girata a modo suo: [(contorno, su, y, gradi, distanza)]."""
    out = []
    for c, su, y, g, via in sagome:
        x_ = Vector((math.cos(g), math.sin(g), 0))
        out.append(piastra(c, (-su, y, z - via - spesso), x_, (-math.sin(g), math.cos(g), 0), spesso, min(0.25, spesso * 0.4)))
    return somma(out)


def _brina(_):
    """Crosta di ghiaccio: un velo dal bordo irregolare sul fianco e granelli di tutte le misure, anche sulla testa."""
    import random
    seme = random.Random(7)
    y = VALV.y - VY
    velo = piastra(_macchia(29.0, 14.0, seme, 40, 0.16), (VALV.x + 2, y - 0.03, VALV.z), (1, 0, 0), (0, 0, -1), 0.7, 0.25)
    if velo.dimensions.y and max((velo.matrix_world @ Vector(c)).y for c in velo.bound_box) > y:       # deve crescere verso fuori
        velo = piastra(_macchia(14.0, 29.0, random.Random(7), 40, 0.16), (VALV.x + 2, y - 0.03, VALV.z), (0, 0, -1), (1, 0, 0), 0.7, 0.25)
    out = [velo]
    for _ in range(150):
        u, w = (seme.random() * 2 - 1), (seme.random() * 2 - 1)
        if u * u + w * w > 0.86:
            continue
        r = 0.7 + 2.4 * seme.random() ** 2
        out.append(giro([(0, -0.3), (r, -0.3), (r * 0.92, r * 0.3), (r * 0.6, r * 0.62), (0, r * 0.75)], Vector((VALV.x + 2 + u * 27, y - 0.6, VALV.z + w * 12.6)), SX, 10))
    for _ in range(46):
        t, d = seme.random() * 2 * math.pi, 7 + 9 * seme.random()
        r = 0.6 + 1.6 * seme.random() ** 2
        out.append(giro([(0, -0.3), (r, -0.3), (r * 0.92, r * 0.3), (r * 0.6, r * 0.62), (0, r * 0.75)], VALV + SU * (VX + 12 - (d - 6) * 0.15) + Vector((0, d * math.cos(t), d * math.sin(t))), SU, 10))
    return somma(out)


def evaporatore_clima(variante="nuovo"):
    su0, su1, y0, y1, z0, z1 = EVA
    n = round((y1 - y0) / QE["passo_tubi"])
    p, zc, m = (y1 - y0) / n, (z0 + z1) / 2, (z1 - z0) / 2
    ym = lambda k: y0 + p * (k + 0.5)  # noqa: E731
    piastre = []
    for k in range(n):
        piastre.append(blocco((-(su0 + su1) / 2, ym(k), zc), ((su1 - su0) / 2 - 8, 1.6, m - 0.5), 0.6))
    ferri = somma(piastre)
    for su in (su0 + 9, su1 - 9):                 # serbatoietti in cima e in fondo
        for dz in (-m / 2, m / 2):
            fondi(ferri, scatola(su - 9, su + 9, y0, y1, zc + dz - m / 2 + 1, zc + dz + m / 2 - 1, 5.0))
    # Tubi verso la valvola: salgono dal serbatoio alto e girano in avanti
    zv = VALV.z + VZ
    for bocca, r, dz in ((BOCCA_LIQ, QV["foro_liquido_uscita"] / 2 - 0.1, -m / 2), (BOCCA_GAS, QV["foro_gas"] / 2 - 0.1, m / 2)):
        l = morbida([Vector((bocca.x, bocca.y, zv - 8)), Vector((bocca.x, bocca.y, zc + dz)), A(su1 - 8, bocca.y, zc + dz)], r + 3, 2.0)
        fondi(ferri, tubo(l, r, 32))
        sottrai(ferri, asta(Vector((bocca.x, bocca.y, zv - 12)), Vector((bocca.x, bocca.y, zv + 40)), r - 1.3, 24, 0.1))
    pia = blocco(A(660.0, -640.0, zv + 5.05), (26, 21, 5), 1.0)
    meno(pia, [asta(Vector((q.x, q.y, zv - 9)), Vector((q.x, q.y, zv + 20)), r + 0.02, 40, 0) for q, r in ((BOCCA_LIQ, QV["foro_liquido_uscita"] / 2 - 0.1), (BOCCA_GAS, QV["foro_gas"] / 2 - 0.1))])
    meno(pia, [filettata("vite_valvola_clima", v + AV * GIOCO, AV, 2 * VZ - 2) for v in VITI_VALV])
    alette = [blocco((-(su0 + su1) / 2, (ym(k) + ym(k + 1)) / 2, zc), ((su1 - su0) / 2 - 18.2, p / 2 - 1.62, m - 1), 0) for k in range(n - 1)]
    male = variante != "nuovo"
    out = [(ferri, "alluminio", ALLUMINIO if not male else OSSIDATO), (pia, "piastrina", GREZZO), (somma(alette) if len(alette) == 1 else unisci(alette, "alette"), "alette", ((0.62, 0.63, 0.65), 0.8, 0.5) if not male else ((0.20, 0.19, 0.15), 0.1, 0.95))]
    if male:
        import random
        seme = random.Random(4)
        feltro = []
        for _ in range(74):         # piu' fitta dove l'aria entra, in alto
            r = 2.0 + 15.0 * seme.random() ** 2.2
            su, y = su0 + 26 + (su1 - su0 - 52) * seme.random() ** 0.7, y0 + 16 + seme.random() * (y1 - y0 - 32)
            feltro.append((_macchia(r, r * (0.45 + 0.5 * seme.random()), seme, 18, 0.5), su, y, seme.random() * 6.28, 0.1 + 0.9 * seme.random()))
        feltro = [_sparse(feltro, z0, 0.6)]
        out.append((somma(feltro), "feltro", ((0.22, 0.21, 0.18), 0.0, 1.0)))
    return finito("evaporatore_clima", out)


def termostato_clima(variante="nuovo"):
    q = quote("termostato_clima")
    l, h, s = q["lunghezza"] / 2, q["larghezza"] / 2, q["spessore"] / 2
    o = blocco(TERMOSTATO, (h, l, s), 2.0)
    fondi(o, blocco(TERMOSTATO + DX * (l + 8), (8, 9, 6), 1.0))
    meno(o, [blocco(TERMOSTATO + DX * (l + 14), (6, 9, 4.4), 0.4)] + [asta(TERMOSTATO + DX * (l + 3.9) + SU * d, TERMOSTATO + DX * (l + 14) + SU * d, 0.85, 16, 0) for d in (-3.6, 0, 3.6)])
    pin = [asta(TERMOSTATO + DX * (l + 4) + SU * d, TERMOSTATO + DX * (l + 14) + SU * d, 0.8, 12, 0.2) for d in (-3.6, 0, 3.6)]
    su1 = EVA[1]
    filo = tubo(morbida([TERMOSTATO + SX * (l + 0.05), TERMOSTATO + SX * (l + 12), A(su1 - 8, -625.0 + 0.0, TERMOSTATO.z - 7.4), A(su1 - 40, -625.0, TERMOSTATO.z - 7.4)], 9, 2), 1.15, 12)
    sonda = asta(A(su1 - 40.05, -625.0, TERMOSTATO.z - 7.4), A(su1 - 70, -625.0, TERMOSTATO.z - 7.4), 1.2, 16, 0.4)
    return finito("termostato_clima", [(o, "scatola", BIANCO if variante == "nuovo" else ((0.62, 0.52, 0.36), 0.0, 0.7)), (somma(pin), "piedini", ZINCATO), (filo, "filo", NERO), (sonda, "sonda", OTTONE)])


def filtro_abitacolo(variante="nuovo"):
    q = quote("filtro_abitacolo")
    su0, y0, z0 = EVA[0] - 1.0, -726.0, 349.0
    su1, y1, z1 = su0 + q["lunghezza"], y0 + q["larghezza"], z0 + q["spessore"]
    tel = scatola(su0, su1, y0, y1, z0, z1, 0.6)
    meno(tel, [scatola(su0 + 7, su1 - 7, y0 + 7, y1 - 7, z0 - 3, z1 + 3, 0)])
    # Carta a pieghe: una fisarmonica sola
    n = 24
    passo = (su1 - su0 - 14.2) / n
    a, cc = [], []
    for k in range(n + 1):
        su = su0 + 7.1 + passo * k
        a.append((su, z0 + 1.5 if k % 2 else z1 - 1.5))
    linea = LineString(a[1:-1]).buffer(0.55, 2, cap_style=2, join_style=2)
    carta = fetta(linea.simplify(0.01), y0 + 7.05, y1 - 7.05, 0)
    del cc
    male = variante != "nuovo"
    out = [(tel, "telaio", ((0.80, 0.80, 0.78), 0.0, 0.8)), (carta, "carta", ((0.90, 0.90, 0.87), 0.0, 0.95) if not male else ((0.24, 0.22, 0.18), 0.0, 1.0))]
    if male:
        import random
        seme = random.Random(2)
        foglie = [(_foglia(16 + 30 * seme.random(), seme), su0 + 22 + seme.random() * 160, y0 + 22 + seme.random() * 132, seme.random() * 6.28, 0.1 + 2.2 * seme.random()) for _ in range(24)]
        foglie = [_sparse(foglie, z0, 0.45)]
        out.append((somma(foglie), "foglie", ((0.25, 0.14, 0.05), 0.0, 0.9)))
    return finito("filtro_abitacolo", out)


def scatola_clima(variante="buona"):
    import scatola_riscaldatore as M
    M.CASSA = (365.0, 690.0, -741.0, -540.0, 345.0, 560.0)
    dx, sx = M.meta(True), M.meta(False)
    zv = VALV.z + VZ + 10.1
    # Finestra della valvola davanti, apertura della vaschetta condensa a sinistra
    apri = [scatola(628.0, 687.5, -668.0, -612.0, 335.0, 352.0, 0)]
    meno(dx, [scatola(628.0, 687.5, -668.0, -612.0, 335.0, 352.0, 0), scatola(*FORO_N86, 1.5)])      # la spina del termostato passa dal fianco
    meno(sx, apri + [scatola(392.0, 626.0, -760.0, -735.0, 351.5, 447.0, 0)] + [filettata("vite_condensa_clima", v, SX) for v in VITI_CONDENSA])
    del zv
    return finito("scatola_clima", [(dx, "guscio_dx", ((0.16, 0.17, 0.18), 0.0, 0.6)), (sx, "guscio_sx", ((0.16, 0.17, 0.18), 0.0, 0.6))])


def vaschetta_condensa(variante="buona"):
    q = quote("vaschetta_condensa")
    s, r = q["spessore"], q["diametro_scarico"] / 2
    o = scatola(374.0, 644.0, -748.0, -741.05, 352.0, 446.0, 1.5)
    meno(o, [scatola(394.0, 624.0, -746.0, -730.0, 354.0, 444.0, 0.5)])
    for su in (420.0, 470.0, 520.0, 570.0):
        fondi(o, scatola(su - 1.2, su + 1.2, -751.0, -747.0, 356.0, 442.0, 0.4))
    fondi(o, asta(A(402.0, -744.0, 399.0), A(402.0, -778.0, 399.0), r, 40, 0.5))
    fondi(o, asta(A(406.0, -772.0, 399.0), A(352.0, -772.0, 399.0), r + 0.4, 40, 0.5))
    meno(o, [asta(A(402.0, -738.0, 399.0), A(402.0, -771.3, 399.0), r - s, 32, 0.1), asta(A(403.7, -772.0, 399.0), A(340.0, -772.0, 399.0), r - s - 0.3, 32, 0.1)] + [foro(v, SX, 2.9) for v in VITI_CONDENSA])
    out = [(o, "plastica", ((0.16, 0.17, 0.18), 0.0, 0.6))]
    if variante != "buona":
        out.append((asta(A(385.0, -772.0, 399.0), A(362.0, -772.0, 399.0), r - s - 0.05, 24, 1.0), "tappo", ((0.16, 0.11, 0.05), 0.0, 1.0)))
    return finito("vaschetta_condensa", out)


# === Anelli e tappi =====================================================================================================
def anello_or(id_, variante):
    """Asse lungo Z, centrato."""
    q = quote(id_)
    c = q["corda"] / 2
    R = q["diametro"] / 2 - c + 0.02
    pr = [(R + c * math.cos(a), c * math.sin(a)) for a in (2 * math.pi * k / 20 for k in range(20))]
    if variante != "nuovo":
        pr = [(r, max(-c * 0.55, min(c * 0.55, z))) for r, z in pr]
    o = tornito(id_, pr, 72)
    return finito(id_, [(o, "gomma", VERDE_OR if variante == "nuovo" else ((0.03, 0.14, 0.07), 0.0, 0.9))])


def tappo(id_, colore):
    """z=0 = orlo del raccordo. Il tappo lo copre da sopra."""
    q = quote(id_)
    r, rp, h = q["diametro"] / 2, q["diametro_presa"] / 2, q["altezza"]
    o = tornito(id_, [(0, 0.6), (rp - 2.4, 0.6), (rp - 2.4, 0.05), (rp + 0.3, 0.05), (rp + 0.3, -h + 4), (r, -h + 4), (r, 2.2), (r - 1.2, 3.4), (0, 3.4)], 60)
    for k in range(20):
        a = 2 * math.pi * k / 20
        from comune import cilindro
        fondi(o, cilindro((r * math.cos(a), r * math.sin(a), -h + 5), (r * math.cos(a), r * math.sin(a), 2.0), 0.8, 12, 0.2))
    return finito(id_, [(o, "plastica", colore)])


# === Stazione di ricarica ===============================================================================================
def stazione_clima(variante="pronta"):
    """Carrello da officina senza marca: bombola sulla bilancia, pompa del vuoto, quattro manometri, schermo, ampolle dell'olio, tubi rosso e blu fino alle prese."""
    q = quote("stazione_clima")
    H, L, Pz = q["altezza"], q["larghezza"], q["profondita"]
    S = STAZIONE
    fronte = SX                                     # guarda verso l'auto
    lato = IND
    p = lambda u, l, f: S + SU * u + lato * l + fronte * f  # noqa: E731
    # Cassa: fianco sagomato, curvo davanti
    import shapely.geometry as G
    fianco = G.Polygon([(-Pz / 2, 150), (Pz / 2 - 40, 150), (Pz / 2, 210), (Pz / 2, 560), (Pz / 2 - 30, 700), (Pz / 2 - 120, H - 60), (Pz / 2 - 170, H), (-Pz / 2 + 40, H), (-Pz / 2, H - 40)]).buffer(-18).buffer(18)
    def lastra(sag, l0, l1, sm=2.0):
        c = list(sag.exterior.coords)[:-1]
        z = fronte.cross(SU)
        inizio = l0 if z.dot(lato) > 0 else l1
        return piastra(c, S + lato * inizio, fronte, SU, l1 - l0, sm)
    cassa = lastra(fianco, -L / 2, L / 2, 10.0)
    meno(cassa, [lastra(fianco.buffer(-6), -L / 2 + 6, L / 2 - 6, 4.0)])
    # Vano aperto sul retro per bombola e pompa
    meno(cassa, [blocco(p(430, 0, -Pz / 2), (240, 40, L / 2 - 45), 12.0)])
    # Pannello inclinato
    n = Vector((H - 60 - 700, 0, 0)).length
    vers = (SU * (H - 760) + fronte * -90).normalized()
    fuori = (fronte * (H - 760) + SU * 90).normalized()
    centro = p(700, 0, Pz / 2 - 30) + vers * 150
    def sul_pannello(a, c, e=0.0):
        return centro + vers * a + lato * c + fuori * e
    def tavola(a0, a1, c0, c1, e0, e1, sm=1.0):
        z = lato.cross(vers)
        base = sul_pannello(0, 0, e0 if z.dot(fuori) > 0 else e1)
        return piastra([(c0, a0), (c1, a0), (c1, a1), (c0, a1)], base, lato, vers, e1 - e0, sm)
    pannello = tavola(-142, 142, -L / 2 + 26, L / 2 - 26, 0.1, 5.0, 2.0)
    cornice = tavola(-30, 100, -96, 96, 5.05, 13.0, 3.0)
    meno(cornice, [tavola(-22, 92, -86, 86, 4.0, 20.0, 0)])
    schermo = tavola(-21.9, 91.9, -85.9, 85.9, 5.05, 8.0, 0.3)
    quadri, lancette, ghiere, vetri = [], [], [], []
    posti = {"alta": (62, 176, 44), "bassa": (62, -176, 44), "vuoto": (-62, -176, 34), "bombola": (-62, 176, 34)}
    for nome, (a, c, r) in posti.items():
        o = sul_pannello(a, c)
        ghiere.append(giro([(r - 3, 5.05), (r + 4, 5.05), (r + 4, 17), (r + 1, 19), (r - 3, 19)], o, fuori, 72))
        quadri.append(giro([(0, 5.05), (r - 3.1, 5.05), (r - 3.1, 9), (0, 9)], o, fuori, 72))
        lancette.append((nome, o, r))
    tasti = [asta(sul_pannello(-72, c, 5.05), sul_pannello(-72, c, 9.5), 9, 32, 1.2) for c in (-78, -48, -18)]
    verde, rosso = asta(sul_pannello(-72, 42, 5.05), sul_pannello(-72, 42, 11), 13, 40, 1.5), asta(sul_pannello(-72, 82, 5.05), sul_pannello(-72, 82, 11), 13, 40, 1.5)
    ferri = []
    for nome, o, r in lancette:
        g = -2.36                                     # tutte a zero, in basso a sinistra
        d = vers * math.cos(g) + lato * math.sin(g) * (1 if lato.cross(vers).dot(fuori) > 0 else -1)
        ferri.append((nome, somma([asta(o + fuori * 11.5 - d * 7, o + fuori * 11.5 + d * (r - 9), 1.0, 12, 0.2), asta(o + fuori * 9.1, o + fuori * 13.5, 3.4, 24, 0.5)])))
    # Bombola sulla bilancia, pompa, filtro
    zc = -Pz / 2 + 175
    bilancia = blocco(p(178, 70, zc), (10, 130, 130), 4.0)
    bom = giro([(0, 192), (112, 192), (120, 204), (120, 430), (104, 470), (60, 492), (22, 496), (22, 520), (0, 520)], S + lato * 70 + fronte * zc, SU, 72)
    valv = [asta(p(505, 70, zc) + lato * -46, p(505, 70, zc) + lato * 46, 7, 24, 1.0)] + [asta(p(505, 70 + v * 52, zc), p(505, 70 + v * 60, zc), 15, 12, 1.0) for v in (-1, 1)]
    pompa = somma([asta(p(225, -150, zc - 110), p(225, -150, zc + 20), 52, 48, 2), blocco(p(222, -150, zc + 72), (48, 50, 42), 6), blocco(p(166, -150, zc - 20), (6, 100, 46), 1)])
    # Ampolle: olio nuovo, tracciante, olio recuperato
    vetri = [asta(p(660, c, -Pz / 2 - 42), p(790, c, -Pz / 2 - 42), 25, 40, 1.0) for c in (-150, 0, 150)]
    for v, c in zip(vetri, (-150, 0, 150)):
        sottrai(v, asta(p(664, c, -Pz / 2 - 42), p(800, c, -Pz / 2 - 42), 22.5, 40, 0.5))
    liq = [asta(p(664.1, c, -Pz / 2 - 42), p(664.1 + h, c, -Pz / 2 - 42), 22.4, 40, 0.5) for c, h in ((-150, 84), (0, 46), (150, 18))]
    tappi = []
    for c in (-150, 0, 150):
        tappi += [asta(p(790.1, c, -Pz / 2 - 42), p(812, c, -Pz / 2 - 42), 27, 40, 1.0), asta(p(640, c, -Pz / 2 - 42), p(659.9, c, -Pz / 2 - 42), 27, 40, 1.0), asta(p(650, c, -Pz / 2 - 40), p(650, c, -Pz / 2 + 2), 9, 24, 0.5)]
    # Ruote e maniglia
    ruote, cerchi = [], []
    for v in (-1, 1):
        c = p(100, v * (L / 2 - 20), -Pz / 2 + 70)
        ruote.append(giro([(62, -20), (96, -20), (100, -14), (100, 14), (96, 20), (62, 20)], c, lato, 72))
        cerchi.append(giro([(10.1, -12), (18, -14), (61.9, -10), (61.9, 10), (18, 14), (10.1, 12)], c, lato, 48))
        c = p(38, v * (L / 2 - 50), Pz / 2 - 90)
        ruote.append(giro([(12, -14), (36, -14), (38, -10), (38, 10), (36, 14), (12, 14)], c, lato, 48))
        cerchi.append(giro([(0, -17), (11.9, -17), (11.9, 17), (0, 17)], c, lato, 32))
    telaio = [blocco(p(142, 0, 0), (7.9, Pz / 2 - 12, L / 2 - 12), 3.0), asta(p(100, -L / 2 + 42, -Pz / 2 + 70), p(100, L / 2 - 42, -Pz / 2 + 70), 10, 32, 0.5)]
    telaio += [blocco(p(120, v * 170, -Pz / 2 + 70), (20, 12, 12), 1.0) for v in (-1, 1)]
    for v in (-1, 1):
        telaio.append(blocco(p(95, v * (L / 2 - 80), Pz / 2 - 90), (42, 10, 8), 1.0))
        telaio.append(asta(p(38, v * (L / 2 - 90), Pz / 2 - 90), p(38, v * (L / 2 - 50) - v * 17.5, Pz / 2 - 90), 7, 24, 0.3))
    maniglia = tubo(morbida([p(H - 60, -L / 2 + 60, -Pz / 2 + 2), p(H + 10, -L / 2 + 60, -Pz / 2 - 60), p(H + 10, L / 2 - 60, -Pz / 2 - 60), p(H - 60, L / 2 - 60, -Pz / 2 + 2)], 28, 5), 13, 32)
    # Tubi fino alle prese dell'auto, con gli attacchi rapidi
    out = [(cassa, "cassa", ((0.62, 0.05, 0.04), 0.0, 0.4)), (pannello, "pannello", ((0.10, 0.10, 0.11), 0.0, 0.6)), (cornice, "cornice", NERO), (schermo, "schermo", ((0.02, 0.05, 0.07), 0.0, 0.08)), (somma(quadri), "quadranti", BIANCO), (somma(ghiere), "ghiere", ACCIAIO_SCURO)]
    out += [(f, "lancetta_" + n_, NERO) for n_, f in ferri]
    out += [(somma(tasti), "tasti", ((0.35, 0.36, 0.38), 0.0, 0.5)), (verde, "avvio", ((0.02, 0.42, 0.08), 0.0, 0.4)), (rosso, "stop", ROSSO), (bilancia, "bilancia", ACCIAIO_SCURO), (bom, "bombola", ((0.36, 0.55, 0.72), 0.2, 0.4)), (somma(valv), "rubinetti", OTTONE), (pompa, "pompa", ((0.10, 0.22, 0.42), 0.3, 0.45))]
    out += [(unisci(vetri, "vetri"), "ampolle", ((0.80, 0.84, 0.84), 0.0, 0.1)), (liq[0], "olio_nuovo", ((0.72, 0.55, 0.15), 0.0, 0.1)), (liq[1], "tracciante", ((0.45, 0.75, 0.05), 0.0, 0.1)), (liq[2], "olio_vecchio", ((0.22, 0.13, 0.03), 0.0, 0.1)), (unisci(tappi, "tappi"), "tappi", NERO)]
    out += [(unisci(ruote, "ruote"), "ruote", GOMMA), (unisci(cerchi, "cerchi"), "cerchi", ((0.35, 0.36, 0.37), 0.0, 0.5)), (somma(telaio), "telaio", ACCIAIO_SCURO), (maniglia, "maniglia", NERO)]
    for nome, presa, r, colore, c in (("alta", PRESA_HP, 16.0, ROSSO, 60.0), ("bassa", PRESA_LP, 13.0, BLU, -60.0)):
        top = presa + SU * 24.0
        # attacco rapido: manicotto zigrinato, pomello che apre la valvolina
        corpo = giro([(r / 2 + 0.25, -17), (r / 2 + 6.5, -17), (r / 2 + 7.5, -15), (r / 2 + 7.5, 4), (r / 2 + 5, 6), (r / 2 + 5, 30), (0, 30), (0, 1.0), (r / 2 + 0.25, 1.0)], top, SU, 48)
        pomello = giro([(0, 30.05), (r / 2 + 9, 30.05), (r / 2 + 10, 32), (r / 2 + 10, 44), (r / 2 + 8, 47), (0, 47)], top, SU, 14)
        v = (DX * 0.94 + AV * 0.34).normalized()
        gomito = asta(top + SU * 18 + v * (r / 2 + 3), top + SU * 18 + v * (r / 2 + 34), 6.5, 32, 0.6)
        fondi(corpo, gomito)
        a0 = top + SU * 18 + v * (r / 2 + 34.05)
        fine = p(620, c, Pz / 2 + 0.05)
        capo = asta(fine + fronte * 0, fine + fronte * 24, 11, 6, 0.8)
        l = morbida([a0, a0 + v * 60, A(700.0, -60.0 + c * 0.2, -40.0 + c * 0.6), A(690.0, 150.0, -520.0 + c), A(330.0, 210.0, -770.0 + c * 0.9), fine + fronte * 80, fine + fronte * 24.05] if False else [a0, a0 + v * 70 + SU * 14, A(790.0, 10.0, 40.0 + c * 0.5), A(800.0, 175.0, -160.0 + c * 0.5), A(420.0, 215.0 + c * 0.2, -430.0 + c), A(330.0, -20.0 + 0.2 * c, -760.0 + c * 0.9) if False else A(210.0, 190.0, -610.0 + c), fine + fronte * 95 + GIU * 40, fine + fronte * 24.05], 60, 6)
        out += [(tubo(l, 6.8, 20), "tubo_" + nome, colore), (somma([corpo]), "attacco_" + nome, ALLUMINIO), (pomello, "pomello_" + nome, colore), (capo, "raccordi", OTTONE)]
    del n
    return finito("stazione_clima", out)
