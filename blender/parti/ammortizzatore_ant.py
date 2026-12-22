"""Ammortizzatore anteriore destro, senza molla. Asse Z = stelo, z=0 = altezza del bullone superiore del montante.

+X = lato ruota (li' stanno i bulloni), +Y = avanti, -Y = indietro.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import Point, box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import bpy  # noqa: E402, F401  rende disponibile mathutils
from mathutils import Matrix  # noqa: E402
from comune import (carica, chiudi, cilindro, estruso, fondi, materiale, posa, rifinisci, ruggine,  # noqa: E402
                    sottrai, tornito, unisci, uv_cubica, vesti)
from minuteria import genera  # noqa: E402

ID = "ammortizzatore_ant"
SOTTO = 24.0  # la staffa scende sotto il bullone inferiore
GOLA_GOMMINO = 10.0  # raggio della gola del gommino, dalla scheda del tubo
PIANO_XZ = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_quaternion()


def quote():
    return {k: v["valore"] for k, v in carica(ID)["quote"].items()}


def contorno(area):
    return list(area.simplify(0.03).exterior.coords)[:-1]


def verticale(area, y0, y1):
    """Lamiera con sagoma nel piano (x, z) e spessore tra y0 e y1."""
    return posa(estruso("lamiera", contorno(area), -y1, -y0), (0, 0, 0), PIANO_XZ)


def saldato(q, specchio=1):
    """Tubo, staffa, piattello e linguette: un solo pezzo verniciato."""
    r, s, m = q["diametro_corpo"] / 2, q["spessore_staffa"], q["luce_staffa"] / 2
    fondo = -q["interasse_bulloni"] - SOTTO
    cima = fondo + q["lunghezza_corpo"]
    ogg = tornito("tubo", [(0, fondo + 4), (r - 3, fondo + 4), (r, fondo + 7), (r, cima - 6), (0, cima - 6)], 96)
    # Staffa: abbraccia il tubo e prosegue con due ali parallele, dove si infila il montante.
    db, fine = q["distanza_bulloni"], q["distanza_bulloni"] + 10
    fuori = unary_union([Point(0, 0).buffer(r + s, 48), box(0, -m - s, fine, m + s)]).buffer(5).buffer(-5)
    dentro = unary_union([Point(0, 0).buffer(r - 1, 48), box(0, -m, fine + 20, m)])
    ali = fuori.difference(dentro)  # aperta verso la ruota: nessun foro interno
    fondi(ogg, estruso("staffa", contorno(ali), fondo, fondo + q["altezza_staffa"], 0.4))
    for z in (0, -q["interasse_bulloni"]):
        sottrai(ogg, cilindro((db, -40, z), (db, 40, z), q["diametro_foro_bulloni"] / 2, 48, 0.1))
    # Piattello della molla: fuori asse, piano d'appoggio a zp-2,5 e rilievo che centra la spira bassa (interno 126 mm).
    zp, rp, e = cima - q["distanza_piattello"], q["diametro_piattello"] / 2, q["eccentricita_piattello"]
    piatto = tornito("piattello", [(0, zp + 4.5), (56, zp + 4.5), (60, zp - 2.5), (rp - 1.5, zp - 2.5), (rp, zp - 3.5), (rp, zp - 7),
                                   (rp - 2.5, zp - 7), (rp - 2.5, zp - 5), (57.5, zp - 5), (54, zp + 2), (0, zp + 2)], 128)
    fondi(ogg, posa(piatto, (e, 0, 0)))
    fondi(ogg, tornito("collare", [(r - 1, zp - 22), (r + 1.5, zp - 22), (r + 2.5, zp - 20), (r + 2.5, zp - 6), (r - 1, zp - 6)], 96))
    # Fermo contro cui si appoggia la punta della molla (che parte a 93 gradi, vedi molla_ant).
    fondi(ogg, posa(estruso("fermo", [(-2.5, 62 * specchio), (2.5, 62 * specchio), (2.5, 72 * specchio), (-2.5, 72 * specchio)], zp - 3.5, zp + 7, 0.6), (e, 0, 0)))
    # Linguetta del tirante della barra stabilizzatrice, davanti al tubo.
    zb = cima - q["distanza_attacco_barra"]
    fondi(ogg, verticale(unary_union([Point(-36, zb).buffer(13, 24), box(-36, zb - 16, 3, zb + 16)]).convex_hull, r - 3.5, r))
    sottrai(ogg, cilindro((-36, 0, zb), (-36, 60, zb), 5.2, 40, 0.1))
    # Linguetta del tubo freno: una U aperta verso l'alto, saldata al tubo. Sta di traverso al tubo freno.
    gz, a = q["gommino_y"], math.radians(q["gommino_angolo"])
    basso = fondo + q["altezza_staffa"] + 2  # non deve urtare la linguetta del montante quando la gamba esce
    lama = unary_union([box(-26, basso, 12.7, gz + 5), Point(0, gz).buffer(14.5, 32)])
    lama = lama.intersection(box(-26, basso, 12.7, gz + 7)).difference(unary_union([Point(0, gz).buffer(GOLA_GOMMINO + 0.3, 32), box(-GOLA_GOMMINO + 0.4, gz, GOLA_GOMMINO - 0.4, gz + 30)]))
    piano = Matrix(((math.cos(a), 0, math.sin(a)), (math.sin(a), 0, -math.cos(a)), (0, 1, 0))).to_quaternion()
    fondi(ogg, posa(estruso("linguetta", contorno(lama), -1.5, 1.5, 0.3), (q["gommino_x"], q["gommino_avanti"], 0), piano))
    # Linguetta posteriore per il fermaglio del cavo ABS, aperta all'indietro.
    zf, yf = q["fermaglio_y"], q["fermaglio_indietro"]
    lingua = box(-8, -yf - 4, 8, -r + 3).difference(unary_union([Point(0, -yf).buffer(4.4, 24), box(-3.6, -yf - 20, 3.6, -yf)]))
    fondi(ogg, estruso("lingua", contorno(lingua), zf - 1.5, zf + 1.5, 0.3))
    return ogg


def crea(variante="nuovo", sinistra=False):
    """A sinistra il resto e' speculare, ma la molla e' la stessa: solo il suo fermo cambia posto."""
    q = quote()
    r, rs = q["diametro_corpo"] / 2, q["diametro_stelo"] / 2
    fondo = -q["interasse_bulloni"] - SOTTO
    cima = fondo + q["lunghezza_corpo"]
    punta = fondo + q["lunghezza_compressa" if variante == "scarico" else "lunghezza_estesa"]
    corpo = saldato(q, -1 if sinistra else 1)
    rc, hc = q["diametro_cappello"] / 2, q["altezza_cappello"]
    cappello = tornito("cappello", [(rs + 0.1, cima - 1), (rs + 2.5, cima), (rc - 2, cima), (rc, cima - 2), (rc, cima - hc), (r + 0.02, cima - hc), (r + 0.02, cima - 5.9), (rs + 0.1, cima - 5.9)], 96)
    rf, p, lf = q["diametro_filetto"] / 2, q["passo_filetto"], q["lunghezza_filetto"]
    profilo = [(0, cima - 5.8), (rs, cima - 5.8), (rs, punta - lf - 1), (rs - 1, punta - lf), (rf - 0.62 * p, punta - lf - 0.01)]
    z = punta - lf + 1.2
    while z < punta - 1.2:
        profilo += [(rf - 0.05, z), (rf - 0.62 * p, z + p / 2)]
        z += p
    stelo = tornito("stelo", profilo + [(rf - 1.4, punta), (0, punta)], 64)
    e = 7 / math.sqrt(3)
    sottrai(stelo, posa(tornito("brugola", [(0, punta - 8), (e, punta - 8), (e, punta + 3), (0, punta + 3)], 6), (0, 0, 0)))
    if variante == "nuovo":
        vesti(corpo, materiale("vernice", (0.018, 0.018, 0.02), 0.0, 0.32))
    else:
        bagnato = variante == "trasudante"
        uv_cubica(corpo, 60)
        img = ruggine("t_ammortizzatore_" + variante, (0.10, 0.09, 0.08), (0.02, 0.016, 0.01) if bagnato else (0.30, 0.19, 0.12), 0.6 if bagnato else 0.35, 141)
        vesti(corpo, materiale("vernice", (0.1, 0.09, 0.08), 0.0, 0.18 if bagnato else 0.8, immagine=img))
    vesti(cappello, materiale("zinco", (0.62, 0.62, 0.62) if variante == "nuovo" else (0.30, 0.26, 0.21), 1.0, 0.35 if variante == "nuovo" else 0.55))
    vesti(stelo, materiale("cromo", (0.78, 0.78, 0.80) if variante != "trasudante" else (0.42, 0.34, 0.22), 1.0, 0.08))
    for o in (corpo, cappello, stelo):
        chiudi(o)
    ogg = unisci([corpo, cappello, stelo], ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    genera(ID, crea)
