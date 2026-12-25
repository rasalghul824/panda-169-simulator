"""Cassetta degli attrezzi: un solo GLB, un oggetto per attrezzo, col nome della voce in game/dati/attrezzi.json.

Sistema di ogni attrezzo da vite: z = asse della vite, +z esce dalla vite, x = manico. Bussole: bocca a z 0. Leve e prolunghe: quadro maschio verso -z, spalla a z 0.
Chiavi: centro della bocca nell'origine. Attrezzi speciali: appoggiati su z 0. Il carrello (`carrello_*`) ha l'origine al centro della base.
"""
import json
import math

from comune import MODELLI, RADICE, chiudi, cilindro, estruso, fondi, materiale, posa, rettangolo, rifinisci, scena_vuota, sottrai, tornito, unisci, vesti

import bpy  # noqa: E402
from mathutils import Euler  # noqa: E402

DATI = json.loads((RADICE / "game/dati/attrezzi.json").read_text(encoding="utf-8"))["attrezzi"]
QUADRO = {"1/4": 6.35, "3/8": 9.525, "1/2": 12.7}
COLORI = {"cromo": ((0.72, 0.73, 0.75), 1.0, 0.22), "nero": ((0.045, 0.045, 0.05), 0.6, 0.5), "gomma": ((0.03, 0.03, 0.033), 0.0, 0.8), "rosso": ((0.55, 0.03, 0.02), 0.0, 0.4), "blu": ((0.02, 0.10, 0.34), 0.0, 0.4),
          "giallo": ((0.80, 0.52, 0.03), 0.0, 0.45), "acciaio": ((0.45, 0.45, 0.46), 1.0, 0.4), "legno": ((0.45, 0.27, 0.12), 0.0, 0.7), "ottone": ((0.72, 0.50, 0.18), 1.0, 0.35), "bianco": ((0.75, 0.75, 0.72), 0.0, 0.5),
          "trasparente": ((0.62, 0.74, 0.78), 0.0, 0.15)}
MAT = {}


def m(o, colore, angolo=35):
    if colore not in MAT:
        MAT[colore] = materiale(colore, *COLORI[colore])
    vesti(o, MAT[colore])
    chiudi(o)
    rifinisci(o, angolo)
    return o


def cil(a, b, r, colore, seg=32):
    return m(cilindro(a, b, r, seg, min(0.6, r / 4)), colore)


def scatola(x0, x1, y0, y1, z0, z1, colore, smusso=0.8):
    return m(estruso("scatola", rettangolo(x0, x1, y0, y1), z0, z1, smusso), colore)


def girato(profilo, colore, seg=40, p=(0, 0, 0), giro=(0, 0, 0)):
    return m(posa(tornito("girato", profilo, seg), p, Euler([math.radians(g) for g in giro])), colore)


def poligono(lati, chiave, z0, z1, giro=0.0):
    e = chiave / 2 / math.cos(math.pi / lati)
    return posa(tornito("poligono", [(0, z0), (e, z0), (e, z1), (0, z1)], lati), (0, 0, 0), Euler((0, 0, math.radians(giro))))


def dodici(chiave, z0, z1):
    """Impronta a 12 punte: due esagoni ruotati di 30 gradi."""
    e = chiave / math.sqrt(3)
    i = chiave / 2 / math.cos(math.radians(15))
    p = [((e if k % 2 == 0 else i * 0.985) * math.cos(math.radians(15 * k)), (e if k % 2 == 0 else i * 0.985) * math.sin(math.radians(15 * k))) for k in range(24)]
    return estruso("dodici", p, z0, z1)


def stella(diametro, z0, z1):
    p = [((diametro / 2 * (0.86 + 0.14 * math.cos(math.radians(6 * a)))) * math.cos(math.radians(a)), (diametro / 2 * (0.86 + 0.14 * math.cos(math.radians(6 * a)))) * math.sin(math.radians(a))) for a in range(0, 360, 6)]
    return estruso("stella", p, z0, z1)


def bussola(v):
    q = {k: x["valore"] for k, x in v["quote"].items()}
    tipo, mis = v["impronta"]
    lato, L, rc = QUADRO[v["attacco"]], q["lunghezza"], q["coda"] / 2
    colore = "nero" if v.get("impatto") else "cromo"
    if tipo == "esagono":
        rb = q["bocca"] / 2
        meta = max(q["profondita"] + 2, L * 0.45) if not v.get("lunga") else L * 0.8
        o = tornito("b", [(0, 0), (rb - 0.6, 0), (rb, 0.6), (rb, meta), (rc, min(meta + abs(rb - rc) + 1, L - 6)), (rc, L - 0.8), (rc - 0.8, L), (0, L)], 48)
        sottrai(o, poligono(6, mis + 0.15, -1, q["profondita"]) if v.get("impatto") or v.get("lunga") else dodici(mis + 0.15, -1, q["profondita"]))
        if v.get("cava"):
            sottrai(o, estruso("taglio", rettangolo(3, rb + 5, -5, 5), -2, L * 0.72))
    else:
        o = tornito("b", [(0, L - 24), (rc - 0.8, L - 24), (rc, L - 23), (rc, L - 0.8), (rc - 0.8, L), (0, L)], 40)
        fondi(o, poligono(6, mis, 0, L - 20) if tipo == "brugola" else stella(q["bocca"], 0, L - 20))
    sottrai(o, poligono(4, lato + 0.2, L - min(lato * 1.1, L * 0.45), L + 1, 45))
    pezzi = [m(o, colore, 25)]
    if v.get("candele"):
        pezzi.append(girato([(5.5, 30), (8.5, 30), (8.5, 38), (5.5, 38)], "gomma", 32))
    return pezzi


def quadro(attacco, colore="cromo"):
    lato = QUADRO[attacco]
    return m(poligono(4, lato - 0.1, -lato * 1.05, 0.5, 45), colore, 20)


def manico(x0, x1, r, z, colore="gomma"):
    p = [(0, x0), (r * 0.8, x0), (r, x0 + 4), (r * 0.86, (x0 + x1) / 2), (r, x1 - 8), (r * 0.7, x1), (0, x1)]
    return girato(p, colore, 28, (0, 0, z), (0, 90, 0))


def leva(i, v):
    L, at = v["quote"]["lunghezza"]["valore"], v["attacco"]
    lato = QUADRO[at]
    k = lato / 12.7
    if v.get("impulsi"):
        return [quadro(at, "acciaio"), girato([(0, 0), (13, 0), (15, 6), (30, 26), (32, 40), (32, 112), (30, 118), (0, 118)], "nero", 40), girato([(0, 117), (31, 117), (33, 122), (33, 176), (28, 191), (0, 191)], "rosso", 40),
                m(posa(estruso("impugnatura", [(-19, -17), (19, -17), (24, 0), (19, 17), (-19, 17), (-22, 0)], 0, 150, 4), (22, 0, 148), Euler((0, math.radians(97), 0))), "gomma"), cil((60, 0, 112), (60, 0, 122), 5, "acciaio"),
                cil((168, 0, 128), (186, 0, 126), 7, "ottone")]
    if v.get("sblocco"):
        return [quadro(at), girato([(0, 0), (12, 0), (13, 2), (13, 20), (0, 20)], "cromo"), scatola(-13, 13, -7, 7, 14, 36, "cromo", 2), scatola(4, 34, -13, 13, 20, 38, "cromo", 3), cil((30, 0, 29), (L - 130, 0, 29), 8.5, "cromo"), manico(L - 135, L - 18, 15, 29)]
    if i == "giravite_14":
        return [quadro(at), cil((0, 0, 0), (0, 0, 60), 4, "cromo"), girato([(0, 55), (8, 55), (14, 62), (12, 74), (15, 95), (15, 138), (10, 150), (0, 150)], "rosso", 6), girato([(12, 80), (15.6, 84), (15.6, 128), (12, 132)], "gomma", 24)]
    z = 13 * k
    testa = 20 * k
    if "dinamometrica" in v:
        r = 9 * k + 3
        return [quadro(at), girato([(0, 0), (testa - 1, 0), (testa, 1.5), (testa, 24 * k), (testa - 2, 26 * k), (0, 26 * k)], "cromo"), cil((testa - 3, 0, z), (L - 130, 0, z), r, "cromo"), girato([(r + 0.2, 0), (r + 2.5, 1), (r + 2.5, 26), (r + 0.2, 27)], "nero", 40, (L - 160, 0, z), (0, 90, 0)),
                manico(L - 131, L - testa, r + 5, z), scatola(testa + 25, testa + 62, -r * 0.55, r * 0.55, z + r - 2, z + r + 0.8, "bianco", 0.3)]
    # Testa a goccia, leva del verso, manico bicolore.
    o = tornito("testa", [(0, 0), (testa - 1, 0), (testa, 1), (testa, 23 * k), (testa - 2, 25 * k), (0, 25 * k)], 40)
    fondi(o, estruso("collo", [(5 * k, -testa * 0.8), (testa * 2.1, -7 * k), (testa * 2.1, 7 * k), (5 * k, testa * 0.8)], 3 * k, 22 * k, 1.5 * k))
    fine = L - testa
    return [quadro(at), m(o, "cromo"), cil((testa * 1.8, 0, z), (fine * 0.55, 0, z), 7 * k, "cromo"), manico(fine * 0.52, fine, 13.5 * k + 1, z), manico(fine * 0.62, fine * 0.66, 14.2 * k + 1, z, "rosso"),
            m(posa(estruso("verso", [(-3 * k, -3 * k), (16 * k, -2 * k), (16 * k, 2 * k), (-3 * k, 3 * k)], 0, 4 * k, 0.8 * k), (0, 0, 24.5 * k), Euler((0, 0, math.radians(35)))), "nero")]


def prolunga(v):
    L, lato = v["quote"]["lunghezza"]["valore"], QUADRO[v["attacco"]]
    rg, r = lato * 0.86, lato * 0.55
    if v.get("snodo"):
        giu = tornito("g", [(0, 0), (rg, 0), (rg, L * 0.3), (0, L * 0.3)], 32)
        su = tornito("s", [(0, L * 0.62), (rg, L * 0.62), (rg, L), (0, L)], 32)
        sottrai(su, poligono(4, lato + 0.2, L - lato, L + 1, 45))
        s = L * 0.46
        return [quadro(v["attacco"]), m(giu, "cromo"), m(su, "cromo"), scatola(-rg, -rg * 0.5, -rg * 0.6, rg * 0.6, L * 0.28, L * 0.56, "cromo", 0.5), scatola(rg * 0.5, rg, -rg * 0.6, rg * 0.6, L * 0.28, L * 0.56, "cromo", 0.5),
                scatola(-rg * 0.6, rg * 0.6, -rg, -rg * 0.5, L * 0.36, L * 0.64, "cromo", 0.5), scatola(-rg * 0.6, rg * 0.6, rg * 0.5, rg, L * 0.36, L * 0.64, "cromo", 0.5), cil((-rg * 0.96, 0, s), (rg * 0.96, 0, s), rg * 0.3, "acciaio"), cil((0, -rg * 0.96, s), (0, rg * 0.96, s), rg * 0.3, "acciaio")]
    o = tornito("p", [(0, 0), (r, 0), (r, L - lato * 2.2), (rg, L - lato * 1.7), (rg, L - 0.8), (rg - 0.8, L), (0, L)], 32)
    sottrai(o, poligono(4, lato + 0.2, L - lato * 1.1, L + 1, 45))
    return [quadro(v["attacco"]), m(o, "cromo", 25)]


def chiave(v):
    tipo, mis = v["impronta"]
    L = v["quote"]["lunghezza"]["valore"]
    if tipo == "brugola":
        e = mis / math.sqrt(3)
        corta = 18 + mis * 1.6
        a = posa(tornito("a", [(0, 0), (e, 0), (e, corta), (0, corta)], 6), (0, 0, 0))
        b = posa(tornito("b", [(0, 0), (e, 0), (e, L), (0, L)], 6), (-e * 0.6, 0, corta - e), Euler((0, math.radians(90), 0)))
        return [m(a, "nero", 20), m(b, "nero", 20)]
    sp = 3.5 + mis * 0.32
    rt = mis * 0.78 + 2.2
    fine = L - rt - ((mis * 1.02 + 2.5) * 1.75 if not v.get("raccordi") else rt * 1.7)
    o = tornito("anello", [(0, 0), (rt - 0.8, 0), (rt, 0.8), (rt, sp - 0.8), (rt - 0.8, sp), (0, sp)], 48)
    fondi(o, posa(estruso("stelo", [(rt * 0.6, -mis * 0.34 - 1.5), (fine, -mis * 0.42 - 1.5), (fine, mis * 0.42 + 1.5), (rt * 0.6, mis * 0.34 + 1.5)], sp * 0.14, sp * 0.86, 0.7), (0, 0, 0)))
    if v.get("raccordi"):
        sottrai(o, estruso("taglio", rettangolo(-rt - 3, 0, -3.4, 3.4), -1, sp + 1))
        t2 = tornito("a2", [(0, 0), (rt - 0.8, 0), (rt, 0.8), (rt, sp - 0.8), (rt - 0.8, sp), (0, sp)], 40)
        fondi(o, posa(t2, (fine + rt * 0.7, 0, 0)))
    else:
        rf = mis * 1.02 + 2.5
        fondi(o, posa(tornito("bocca", [(0, 0), (rf - 0.8, 0), (rf, 0.8), (rf, sp * 1.05 - 0.8), (rf - 0.8, sp * 1.05), (0, sp * 1.05)], 48), (fine + rf * 0.75, 0, 0)))
        t = estruso("luce", rettangolo(-mis * 0.45, rf * 2, -mis / 2 - 0.1, mis / 2 + 0.1), -1, sp + 3)
        sottrai(o, posa(t, (fine + rf * 0.75, 0, 0), Euler((0, 0, math.radians(15)))))
    sottrai(o, dodici(mis + 0.15, -1, sp + 1))
    return [m(o, "cromo", 25)]


def tondo(punti, r, colore):
    """Tubo a gomiti: cilindri uno dopo l'altro."""
    return [cil(a, b, r, colore, 20) for a, b in zip(punti, punti[1:])]


def pinza(L, becco, colore, apri=4):
    out = []
    for s in (-1, 1):
        out.append(m(posa(estruso("ganascia", [(0, s * 1), (becco, s * 0.6), (becco, s * 3), (8, s * 9), (0, s * 10)], 0, 9, 1), (L * 0.62, 0, 0)), "acciaio"))
        out.append(m(estruso("manico", [(L * 0.62 + 2, s * 9), (L * 0.55, s * 4), (0, s * (16 + apri)), (0, s * (26 + apri)), (L * 0.5, s * 16)], -1, 10, 2), colore))
    return out + [cil((L * 0.62 - 2, 0, -2), (L * 0.62 - 2, 0, 11), 7, "acciaio")]


def cacciavite(L, r, punta):
    s = [cil((0, 0, r), (L * 0.58, 0, r), 3.2, "cromo"), girato([(0, 0), (r * 0.7, 0), (r, 6), (r * 0.82, 26), (r, 46), (r, L * 0.42 - 10), (r * 0.6, L * 0.42), (0, L * 0.42)], "rosso", 8, (L * 0.56, 0, r), (0, 90, 0))]
    if punta == "taglio":
        s.append(scatola(-9, 2, -3.2, 3.2, r - 0.6, r + 0.6, "acciaio", 0.2))
    else:
        s.append(girato([(0, 0), (1, 0), (3.1, 6), (0, 6)], "acciaio", 4, (-6, 0, r), (0, 90, 0)))
    return s


SPECIALI = {
    "cric": lambda: [scatola(-250, 250, -90, 90, 40, 90, "rosso", 6), scatola(-190, 60, -45, 45, 88, 130, "rosso", 5), cil((-190, 0, 128), (-190, 0, 145), 48, "acciaio"), *tondo([(210, 0, 90), (330, 0, 260), (520, 0, 700)], 14, "nero"),
                     *[cil((x, y - 14, 30), (x, y + 14, 30), 30, "acciaio") for x in (-215, 215) for y in (-85, 85)]],
    "cavalletti": lambda: [p for y in (-190, 190) for p in [cil((0, y, 150), (0, y, 400), 22, "acciaio"), girato([(0, 0), (30, 0), (24, 170), (0, 170)], "rosso", 24, (0, y, 130)), scatola(-45, 45, y - 24, y + 24, 398, 416, "acciaio", 3),
                                                            *[cil((a * 20, y + b * 20, 160), (a * 110, y + b * 110, 6), 9, "rosso") for a in (-1, 1) for b in (-1, 1)]]],
    "gru": lambda: [scatola(-600, 600, -330, -270, 40, 100, "blu", 5), scatola(-600, 600, 270, 330, 40, 100, "blu", 5), scatola(480, 560, -330, 330, 40, 110, "blu", 5), scatola(480, 560, -40, 40, 100, 1450, "blu", 5),
                    m(posa(estruso("braccio", rettangolo(-1100, 0, -35, 35), -35, 35, 5), (530, 0, 1420), Euler((0, math.radians(8), 0))), "blu"), cil((520, 0, 700), (60, 0, 1440), 32, "nero"), *tondo([(-540, 0, 1540), (-540, 0, 1280)], 8, "acciaio"),
                    *[cil((x, y - 15, 42), (x, y + 15, 42), 42, "gomma") for x in (-560, 520) for y in (-300, 300)]],
    "cric_cambio": lambda: [scatola(-260, 260, -40, 40, 30, 70, "blu", 5), scatola(-40, 40, -260, 260, 30, 70, "blu", 5), cil((0, 0, 60), (0, 0, 420), 38, "blu"), cil((0, 0, 400), (0, 0, 640), 22, "acciaio"), scatola(-170, 170, -130, 130, 640, 660, "acciaio", 4),
                            *[scatola(x - 8, x + 8, y - 25, y + 25, 658, 710, "acciaio", 3) for x in (-160, 160) for y in (-90, 90)], *[cil((x, y, 0), (x, y, 32), 20, "gomma") for x, y in ((-240, 0), (240, 0), (0, -240), (0, 240))]],
    "estrattore_testine": lambda: [m(estruso("c", [(-40, -25), (45, -25), (45, 25), (-40, 25), (-40, 12), (20, 12), (20, -12), (-40, -12)], 0, 20, 2), "nero"), cil((45, 0, 10), (100, 0, 10), 8, "acciaio"), girato([(0, 0), (11, 0), (11, 14), (0, 14)], "acciaio", 6, (92, 0, 10), (0, 90, 0))],
    "compressore_molle": lambda: [p for y in (-55, 55) for p in [cil((0, y, 14), (330, y, 14), 8, "acciaio"), girato([(0, 0), (13, 0), (13, 16), (0, 16)], "acciaio", 6, (326, y, 14), (0, 90, 0)), *[q for x in (40, 230) for q in (scatola(x, x + 34, y - 18, y + 18, 0, 30, "rosso", 4), scatola(x + 6, x + 28, y - 30 if y < 0 else y + 16, y - 16 if y < 0 else y + 30, 0, 46, "rosso", 4))]]],
    "compressore_valvole": lambda: [*tondo([(0, 0, 9), (0, 120, 9), (190, 120, 9), (190, 0, 9)], 9, "acciaio"), cil((150, 0, 9), (290, 0, 9), 7, "acciaio"), *tondo([(280, -40, 9), (280, 40, 9)], 5, "acciaio"), cil((-2, 0, 9), (30, 0, 9), 13, "nero")],
    "estrattore": lambda: [cil((-60, 0, 20), (120, 0, 20), 8, "acciaio"), cil((40, 0, 20), (62, 0, 20), 24, "nero"), *[p for a in (90, 210, 330) for p in tondo([(52, 20 * math.cos(math.radians(a)), 20 + 20 * math.sin(math.radians(a))), (40, 48 * math.cos(math.radians(a)), 20 + 48 * math.sin(math.radians(a))), (-70, 52 * math.cos(math.radians(a)), 20 + 52 * math.sin(math.radians(a)))], 6, "nero")]],
    "mazzuolo": lambda: [cil((0, 0, 28), (270, 0, 28), 11, "legno"), cil((0, -50, 28), (0, 50, 28), 28, "gomma")],
    "martello": lambda: [cil((0, 0, 14), (280, 0, 14), 10, "legno"), scatola(-13, 13, -10, 48, 1, 27, "acciaio", 2), m(estruso("penna", [(-13, -10), (13, -10), (3, -55), (-3, -55)], 1, 27, 1), "acciaio")],
    "cacciaspine": lambda: [cil((0, y, 6), (70, y, 6), r, "acciaio") for y, r in ((0, 1.5), (18, 2.5), (36, 3.5))] + [cil((68, y, 6), (140, y, 6), 6, "nero", 6) for y in (0, 18, 36)],
    "leva": lambda: [m(estruso("lama", [(0, -10), (30, -11), (420, -9), (420, 9), (30, 11), (0, 10)], 2, 10, 1.5), "acciaio"), scatola(400, 540, -14, 14, 0, 18, "gomma", 4)],
    "leva_plastica": lambda: [m(estruso("a", [(0, -4), (12, -12), (180, -10), (200, -16), (200, 16), (180, 10), (12, 12), (0, 4)], y0, y0 + 6, 1.5), "blu") for y0 in (0,)] + [m(posa(estruso("b", [(0, -3), (10, -9), (190, -7), (190, 7), (10, 9), (0, 3)], 0, 6, 1.5), (0, 34, 0)), "blu")],
    "cacciavite_piatto": lambda: cacciavite(230, 15, "taglio"),
    "cacciavite_croce": lambda: cacciavite(210, 15, "croce"),
    "pinza_becchi": lambda: pinza(200, 72, "rosso", 2),
    "pinza_fascette": lambda: pinza(220, 34, "blu", 8) + [cil((166, s * 7, 9), (166, s * 7, 20), 4, "acciaio") for s in (-1, 1)],
    "pinza_anelli": lambda: pinza(180, 40, "giallo", 3),
    "pinzetta_fusibili": lambda: [scatola(0, 58, -7, -4, 0, 8, "giallo", 0.8), scatola(0, 58, 4, 7, 0, 8, "giallo", 0.8), scatola(50, 58, -7, 7, 0, 8, "giallo", 0.8)],
    "chiave_ghiera": lambda: [cil((0, 0, 30), (0, 0, 56), 22, "nero"), *[p for a in (0, 120, 240) for p in tondo([(0, 0, 40), (72 * math.cos(math.radians(a)), 72 * math.sin(math.radians(a)), 40), (72 * math.cos(math.radians(a)), 72 * math.sin(math.radians(a)), 6)], 8, "nero")]],
    "vaschetta": lambda: [m((lambda o: (sottrai(o, tornito("v", [(0, 6), (186, 6), (204, 120), (0, 120)], 40)), o)[1])(tornito("vasca", [(0, 0), (190, 0), (208, 100), (0, 100)], 40)), "nero")],
    "imbuto": lambda: [m((lambda o: (sottrai(o, tornito("v", [(0, -5), (7, -5), (7, 62), (68, 142), (0, 142)], 36)), o)[1])(tornito("imbuto", [(0, 0), (9, 0), (9, 60), (70, 138), (0, 138)], 36)), "giallo")],
    "dime": lambda: [scatola(0, 120, -14, 14, 0, 12, "acciaio", 1.5), scatola(20, 44, -30, 30, 0, 12, "acciaio", 1.5), cil((60, 40, 8), (150, 40, 8), 8, "acciaio"), cil((40, 40, 8), (62, 40, 8), 12, "rosso")],
    "centradisco": lambda: [girato([(0, 0), (7, 0), (7, 25), (10, 28), (10, 60), (13, 64), (13, 150), (0, 150)], "nero", 32, (0, 0, 13), (0, 90, 0))],
    "fascia_segmenti": lambda: [m((lambda o: (sottrai(o, tornito("v", [(0, -2), (39, -2), (39, 90), (0, 90)], 48)), o)[1])(tornito("f", [(0, 0), (41, 0), (41, 80), (0, 80)], 48)), "acciaio"), cil((44, 0, 0), (44, 0, 105), 5, "nero")],
    "ventosa": lambda: [girato([(0, 0), (30, 0), (27, 6), (9, 14), (9, 24), (0, 24)], "gomma", 36), cil((0, 0, 20), (0, 0, 120), 9, "legno")],
    "raschietto": lambda: [scatola(0, 60, -20, 20, 7, 8.2, "acciaio", 0.2), scatola(52, 170, -13, 13, 0, 16, "rosso", 4)],
    "spurgo": lambda: [girato([(0, 0), (32, 0), (32, 100), (14, 122), (14, 136), (0, 136)], "trasparente", 36), *tondo([(0, 0, 130), (0, 0, 175), (60, 0, 190), (110, 0, 120), (115, 0, 10)], 4, "trasparente")],
    "tester": lambda: [scatola(-42, 42, -80, 80, 0, 32, "giallo", 6), scatola(-32, 32, 20, 64, 31, 33.5, "bianco", 0.5), cil((0, -20, 30), (0, -20, 38), 20, "nero"), *tondo([(-14, -70, 28), (-14, -110, 10), (-60, -130, 6)], 2.5, "nero"), *tondo([(14, -70, 28), (14, -115, 10), (70, -140, 6)], 2.5, "rosso"),
                       cil((-60, -130, 6), (-120, -100, 6), 5, "nero"), cil((70, -140, 6), (130, -105, 6), 5, "rosso")],
    "sbloccante": lambda: [girato([(0, 0), (31, 0), (32, 4), (32, 165), (22, 182), (0, 182)], "blu", 40), girato([(0, 181), (10, 181), (9, 198), (0, 198)], "rosso", 24), cil((8, 0, 192), (90, 0, 196), 1.6, "rosso")],
    "goniometro": lambda: [girato([(8, 0), (52, 0), (52, 3), (8, 3)], "bianco", 60), girato([(8, 3), (16, 3), (16, 22), (8, 22)], "nero", 32), *tondo([(-50, 0, 4), (-95, 0, 10), (-120, 0, 60)], 2.2, "acciaio"), m(posa(estruso("ago", [(0, -2), (34, 0), (0, 2)], 3.2, 4.6), (12, 0, 0)), "rosso")],
    "estrattore_viti": lambda: [girato([(0, 0), (11, 0), (12, 2), (12, 28), (0, 28)], "nero", 40, (0, y, 0)) for y in (0, 30, 60)],
    "pasta": lambda: [girato([(0, 0), (34, 0), (34, 46), (0, 46)], "acciaio", 40), girato([(0, 45), (36, 45), (36, 56), (0, 56)], "rosso", 40), girato([(0, 0), (12, 0), (12, 60), (5, 74), (0, 74)], "rosso", 24, (58, 0, 0))],
}
CARRELLO = {"largo": 700.0, "fondo": 420.0, "cassetti": [90.0, 90.0, 90.0, 110.0, 150.0]}


def carrello():
    """Carrello a cinque cassetti e pannello forato. x = larghezza, -y = davanti. I cassetti sono oggetti a parte: scorrono in -y."""
    L, P, H = CARRELLO["largo"], CARRELLO["fondo"], CARRELLO["cassetti"]
    alto = 130 + sum(H) + 12 * len(H) + 14
    fuori = {"carrello_telaio": [scatola(-L / 2, -L / 2 + 14, -P / 2, P / 2, 120, alto, "rosso", 3), scatola(L / 2 - 14, L / 2, -P / 2, P / 2, 120, alto, "rosso", 3), scatola(-L / 2, L / 2, P / 2 - 12, P / 2, 120, alto, "rosso", 3),
                                 scatola(-L / 2, L / 2, -P / 2, P / 2, 112, 128, "rosso", 3), scatola(-L / 2 - 12, L / 2 + 12, -P / 2 - 12, P / 2 + 12, alto, alto + 18, "nero", 5),
                                 *[p for x in (-L / 2 + 60, L / 2 - 60) for y in (-P / 2 + 60, P / 2 - 60) for p in (cil((x - 16, y, 55), (x + 16, y, 55), 55, "gomma"), scatola(x - 24, x + 24, y - 20, y + 20, 100, 114, "acciaio", 2))]]}
    z = alto - 8
    for i, h in enumerate(H):
        z -= h + 12
        fuori[f"carrello_cassetto_{i}"] = [scatola(-L / 2 + 18, L / 2 - 18, -P / 2 + 6, P / 2 - 20, z, z + 5, "nero", 0.5), scatola(-L / 2 + 18, L / 2 - 18, -P / 2 - 8, -P / 2 + 8, z, z + h, "rosso", 3), scatola(-L / 2 + 60, L / 2 - 60, -P / 2 - 24, -P / 2 - 6, z + h - 22, z + h - 8, "acciaio", 3),
                                           scatola(-L / 2 + 18, -L / 2 + 22, -P / 2 + 6, P / 2 - 20, z, z + h * 0.55, "nero", 0.5), scatola(L / 2 - 22, L / 2 - 18, -P / 2 + 6, P / 2 - 20, z, z + h * 0.55, "nero", 0.5), scatola(-L / 2 + 18, L / 2 - 18, P / 2 - 24, P / 2 - 20, z, z + h * 0.55, "nero", 0.5)]
    fuori["pannello_forato"] = [scatola(-700, 700, 0, 8, 0, 760, "acciaio", 1), scatola(-716, 716, -4, 12, -16, 2, "nero", 2), scatola(-716, 716, -4, 12, 758, 776, "nero", 2)]
    return fuori, alto


def crea():
    scena_vuota()
    MAT.clear()
    oggetti = []
    for i, v in DATI.items():
        f = v["famiglia"]
        if f == "mani":
            continue
        p = bussola(v) if f in ("bussole", "inserti") else leva(i, v) if f == "leve" else prolunga(v) if f == "prolunghe" else chiave(v) if f == "chiavi" else SPECIALI[i]()
        oggetti.append(unisci(p, i))
    for n, p in carrello()[0].items():
        oggetti.append(unisci(p, n))
    return oggetti


if __name__ == "__main__":
    tutti = crea()
    bpy.ops.object.select_all(action="SELECT")
    for o in tutti:
        for u in list(o.data.uv_layers):  # nessuna texture: pesano e basta
            o.data.uv_layers.remove(u)
    bpy.ops.export_scene.gltf(filepath=str(MODELLI / "attrezzi.glb"), use_selection=True, export_apply=True)
    print(f"creato attrezzi.glb: {len(tutti)} oggetti, carrello alto {carrello()[1]:.0f}")
