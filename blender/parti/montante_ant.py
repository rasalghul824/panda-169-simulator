"""Montante anteriore destro. Origine: asse ruota, z=0 = faccia interna del disco nuovo.

+Z = lato ruota, -X = alto, +Y = avanti (dove sta la pinza).
La forma viene dalle foto; le posizioni dallo spazio lasciato da disco, supporto pinza, cerchio e gomma.
"""
import math
import sys
from pathlib import Path

import bpy  # noqa: F401  rende disponibile mathutils
from mathutils import Matrix, Vector
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import (carica, chiudi, cilindro, come_fusione, esporta, estruso, fondi, materiale, normale_grana,  # noqa: E402
                    posa, rifinisci, ruggine, scena_vuota, sottrai, tornito, uv_cubica, vesti)
from minuteria import FASE, femmina  # noqa: E402
from minuteria import quote as quote_di  # noqa: E402

ID = "montante_ant"
CENTRO_CUSCINETTO = 1.5  # come nel gioco: faccia del mozzo a 33 mm, cuscinetto 31,5 mm piu' indietro
MEZZO_CUSCINETTO = 16.5
Z_DENTRO, Z_FUORI = -25.0, 22.0
Z_ORECCHIE = -14.0  # faccia che appoggia sul supporto pinza
ANGOLO_SENSORE = 60.0  # dall'indietro verso l'alto

# Rotazioni che portano una sagoma piana (x, y) su un altro piano.
PIANO_XZ = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_quaternion()  # (x, y) -> (x, z), spessore lungo Y


def quote():
    return {k: v["valore"] for k, v in carica(ID)["quote"].items()}


def bulloni(q):
    """[(x, z)] dei due bulloni dell'ammortizzatore, superiore e inferiore."""
    a = math.radians(q["inclinazione"])
    x, z = -q["altezza_bullone_superiore"], -q["rientro_bullone_superiore"]
    return [(x, z), (x + q["interasse_bulloni"] * math.cos(a), z + q["interasse_bulloni"] * math.sin(a))]


def contorno(area):
    area = area.simplify(0.05)
    return list(area.exterior.coords)[:-1]


def scafo(*aree):
    return unary_union(aree).convex_hull


def cerchio(x, y, r):
    return Point(x, y).buffer(r, 24)


def parete(area, y0, y1):
    """Blocco con sagoma nel piano (x, z) e spessore tra y0 e y1."""
    return posa(estruso("parete", contorno(area), -y1, -y0), (0, 0, 0), PIANO_XZ)


def sensore():
    a = math.radians(ANGOLO_SENSORE)
    return -math.sin(a), -math.cos(a)


def getto(q):
    rm = q["diametro_mozzetto"] / 2
    pezzi = [tornito("mozzetto", [(0, Z_DENTRO - 0.8), (rm, Z_DENTRO - 0.8), (rm, Z_FUORI + 0.8), (0, Z_FUORI + 0.8)], 96)]
    # Orecchie della pinza, unite da una costola: il getto resta 1,5 mm sotto la faccia lavorata.
    xp, yp = q["interasse_pinza"] / 2, q["distanza_pinza"]
    ali = unary_union([scafo(cerchio(s * xp, yp, 14), cerchio(s * 24, 14, 24)) for s in (-1, 1)])
    pezzi.append(estruso("orecchie", contorno(unary_union([ali, Polygon([(-40, 20), (40, 20), (34, 44), (-34, 44)])])),
                         Z_ORECCHIE - q["spessore_orecchie"] - 0.8, Z_ORECCHIE - 1.5))
    # Braccio dell'ammortizzatore: sale e rientra verso il centro auto.
    (xs, zs), (xi, zi) = bulloni(q)
    mezzo = q["spessore_linguetta"] / 2
    pezzi.append(parete(scafo(cerchio(xs, zs, 12.3), cerchio(xi, zi, 12.3)), -mezzo - 0.8, mezzo + 0.8))
    pezzi.append(parete(scafo(cerchio(xi, zi, 11.5), cerchio(-34, -14, 8), cerchio(-34, 2, 8)), -mezzo - 0.8, mezzo + 0.8))
    pezzi.append(parete(scafo(cerchio(-60, -38, 7), cerchio(-32, -14, 8), cerchio(-32, 6, 8)), -21, 21))
    # Braccio dello sterzo, all'indietro.
    L = q["braccio_sterzo"]
    ys, xt, zt = -L * math.cos(math.radians(7)), -L * math.sin(math.radians(7)), -q["rientro_testina"]
    pezzi.append(cilindro((xt - 11, ys, zt), (xt + 11, ys, zt), 14, 40, 1.5))
    m = estruso("sterzo", contorno(unary_union([scafo(cerchio(ys, zt, 9), cerchio(-36, -14, 9), cerchio(-36, -4, 9))])), -9, 9)
    m.data.transform(Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))).to_4x4())
    m.data.transform(Matrix.Translation((-0.007, 0, 0)))
    pezzi.append(m)
    # Morsetto della testa sferica, in basso.
    xb, zb = q["distanza_testa_sferica"], -28
    pezzi.append(cilindro((xb - 16, 0, zb), (xb + 16, 0, zb), 15.5, 40, 1.5))
    pezzi.append(parete(box(xb - 14, zb - 25, xb + 14, zb), -15, 15))
    pezzi.append(parete(scafo(box(xb - 14, zb - 4, xb - 6, zb + 13), cerchio(32, -12, 8), cerchio(32, 6, 8)), -13, 13))
    # Rilievo del sensore ABS.
    ux, uy = sensore()
    pezzi.append(cilindro((ux * 34, uy * 34, -17), (ux * 57, uy * 57, -17), 8.5, 32, 1))
    vx, vy = -uy * q["distanza_vite_sensore"], ux * q["distanza_vite_sensore"]
    pezzi.append(cilindro((ux * 32 + vx, uy * 32 + vy, -20.5), (ux * 57.5 + vx, uy * 57.5 + vy, -20.5), 7.5, 32, 1))
    pezzi.append(cilindro((ux * 40, uy * 40, -20.5), (ux * 40 + vx, uy * 40 + vy, -20.5), 7, 32, 1))
    corpo = pezzi[0]
    for p in pezzi[1:]:
        fondi(corpo, p)
    come_fusione(corpo, 0.9, 7, 12000)
    return corpo


def lavora(corpo, q, lucido):
    def taglia(u):
        vesti(u, lucido)
        sottrai(corpo, u)

    fondo, cima = CENTRO_CUSCINETTO - MEZZO_CUSCINETTO, CENTRO_CUSCINETTO + MEZZO_CUSCINETTO
    r, rg, rb = q["diametro_sede_cuscinetto"] / 2 + 0.02, q["diametro_gola_anello"] / 2, q["diametro_battuta"] / 2
    rf = q["diametro_mozzetto"] / 2 + 1  # le spianature restano sul mozzetto e non intaccano i bracci
    # Sede, gola dell'anello elastico e battuta con un solo utensile.
    taglia(tornito("sede", [(0, -60), (rf, -60), (rf, Z_DENTRO), (r + 1.5, Z_DENTRO), (r, Z_DENTRO + 1.5), (r, fondo - q["larghezza_gola_anello"]),
                            (rg, fondo - q["larghezza_gola_anello"]), (rg, fondo - 0.02), (r, fondo - 0.02), (r, cima + 0.02), (rb, cima + 0.02), (rb, cima + 2),
                            (32.7, cima + 2), (32.7, Z_FUORI), (rf, Z_FUORI), (rf, 60), (0, 60)], 128))
    xp, yp, zi = q["interasse_pinza"] / 2, q["distanza_pinza"], Z_ORECCHIE - q["spessore_orecchie"]
    for s in (-1, 1):
        faccia = cilindro((s * xp, yp, zi + 2), (s * xp, yp, Z_ORECCHIE), 12.2, 64, 0.4)
        vesti(faccia, lucido)
        fondi(corpo, faccia)
        taglia(cilindro((s * xp, yp, zi - 30), (s * xp, yp, zi), 13.0, 64, 0.1))
        taglia(cilindro((s * xp, yp, zi - 5), (s * xp, yp, 5), q["diametro_foro_pinza"] / 2, 48, 0.1))
    mezzo = q["spessore_linguetta"] / 2
    (xs, zs), (xi, zz) = bulloni(q)
    zona = Polygon([(xs - 30, zs - 40), (xs - 30, zs + 40), (xi + 27, zz + 40), (xi + 27, zz - 40)])
    taglia(parete(zona, mezzo, 60))
    taglia(parete(zona, -60, -mezzo))
    for x, z in bulloni(q):
        taglia(cilindro((x, -30, z), (x, 30, z), q["diametro_foro_bulloni"] / 2, 48, 0.1))
    # Foro conico della testina: piu' largo in alto, il dado sta sotto. A 10,6 mm sotto l'asse c'e' la faccia del dado.
    L, rt, k = q["braccio_sterzo"], q["diametro_foro_testina"] / 2, 1 / (2 * q["conicita_testina"])
    ys, xt = -L * math.cos(math.radians(7)), -L * math.sin(math.radians(7))
    cono = tornito("cono", [(0, -30), (rt - 19.4 * k, -30), (rt + 40.6 * k, 30), (0, 30)], 48)
    taglia(posa(cono, (xt, ys, -q["rientro_testina"]), Matrix(((0, 0, -1), (0, 1, 0), (1, 0, 0))).to_quaternion()))
    for lato in (-1, 1):
        taglia(cilindro((xt + lato * 10.6, ys, -q["rientro_testina"]), (xt + lato * 40, ys, -q["rientro_testina"]), 11.5, 48, 0.1))
    # Morsetto: foro del perno, taglio e bullone di traverso, che passa accanto al perno.
    xb, zb, rp = q["distanza_testa_sferica"], -28, q["diametro_testa_sferica"] / 2
    taglia(cilindro((xb - 14.7, 0, zb), (xb + 40, 0, zb), rp, 64, 0.1))
    taglia(parete(box(xb - 14.8, zb - 60, xb + 30, zb), -1.5, 1.5))
    taglia(cilindro((xb, -40, zb - 14), (xb, 40, zb - 14), 5.25, 48, 0.1))
    for lato in (-1, 1):
        taglia(cilindro((xb, lato * 14.2, zb - 14), (xb, lato * 45, zb - 14), 9.5, 48, 0.1))
    ux, uy = sensore()
    vx, vy = -uy * q["distanza_vite_sensore"], ux * q["distanza_vite_sensore"]
    taglia(cilindro((ux * 20, uy * 20, -20.5), (ux * 80, uy * 80, -20.5), q["diametro_foro_sensore"] / 2, 40, 0.1))
    # Faccia piana sotto la flangia del sensore e foro M6 cieco, con le gole sulle creste della vite.
    verso = Vector((ux, uy, 0)).to_track_quat("Z", "Y")
    taglia(cilindro((ux * 57 + vx / 2, uy * 57 + vy / 2, -20.5), (ux * 90 + vx / 2, uy * 90 + vy / 2, -20.5), 19, 64, 0.1))
    v = quote_di("vite_sensore_ant")
    foro = femmina(v["diametro_filetto"] / 2, v["passo_filetto"], 43, 61, 63 - v["lunghezza"] + FASE)
    taglia(posa(foro, (vx, vy, -20.5), verso))


def crea(variante="nuovo"):
    q = quote()
    corpo = getto(q)
    grana = normale_grana("n_montante", 0.12, 16)
    if variante == "arrugginito":
        fusione = materiale("fusione", (0.13, 0.075, 0.05), 0.2, 0.9, grana, ruggine("t_montante", (0.34, 0.31, 0.29), (0.36, 0.20, 0.12), 0.65, 121))
        lucido = materiale("lavorato", (0.27, 0.15, 0.09), 0.3, 0.8)
    else:
        fusione = materiale("fusione", (0.24, 0.24, 0.24), 0.8, 0.6, grana)
        lucido = materiale("lavorato", (0.62, 0.62, 0.63), 1.0, 0.32)
    vesti(corpo, fusione)
    lavora(corpo, q, lucido)
    chiudi(corpo)
    uv_cubica(corpo)
    corpo.name = ID
    rifinisci(corpo, 40)
    return corpo


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
