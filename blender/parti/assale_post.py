"""Meta' destra dell'assale: longherone, traversa a torsione tagliata a meta' auto, piatto della molla, attacchi.

Origine: asse ruota, faccia del mozzo su cui appoggia il tamburo. +X = basso, +Y = avanti, +Z = ruota.
"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, cilindro, estruso, fondi, materiale, rifinisci, ruggine, sottrai, uv_cubica, vesti  # noqa: E402
from assale import BOCCOLA, FLANGIA, LINGUETTA, LONGHERONE, MOLLA, OCCHIO, gira  # noqa: E402
from minuteria import fascia, genera, quote  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402  dopo bpy
from mathutils import Vector  # noqa: E402
from shapely.geometry import LineString, Point, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ID = "assale_post"


def pelle(nome, anelli):
    """Solido chiuso tra contorni con lo stesso numero di punti, in mm."""
    bm = bmesh.new()
    v = [[bm.verts.new(Vector(p) * 0.001) for p in a] for a in anelli]
    n = len(v[0])
    bm.faces.new(v[0])
    bm.faces.new(v[-1])
    for a, b in zip(v, v[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(nome)
    bm.to_mesh(mesh)
    bm.free()
    ogg = bpy.data.objects.new(nome, mesh)
    bpy.context.scene.collection.objects.link(ogg)
    return ogg


def curva3(punti, passi=8):
    """Catmull-Rom aperta su tuple di qualsiasi lunghezza."""
    out = []
    for i in range(len(punti) - 1):
        p = [punti[max(i - 1, 0)], punti[i], punti[i + 1], punti[min(i + 2, len(punti) - 1)]]
        for k in range(passi):
            t = k / passi
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(*p)))
    return out + [punti[-1]]


def longherone(q, dentro=0.0):
    """Tubo a sezione rettangolare che curva verso il centro auto. dentro = quanto e' piu' piccola la sezione."""
    x, w, h = q["basso_ammortizzatore"], q["larghezza_braccio"], q["altezza_braccio"]
    zc = sum(LONGHERONE) / 2
    b = BOCCOLA
    linea = curva3([(x, -118, zc, w, h), (x, -75, zc, w, h), (x, -50, zc, w, h), (x - 1, 15, zc - 3, w, h), (x - 14, 90, zc - 30, w, h), (x - 36, 150, zc - 60, 56, 44),
                    (12, q["avanti_traversa"], zc - 68, 52, 48), (-18, 275, zc - 45, 46, 46), (-44, 345, b[2] - 22, 42, 44), (b[0], b[1] - 8, b[2] - 3, 38, 44)])
    if dentro:
        linea = [(x, -160, zc, w, h)] + [p for p in linea if p[1] < 340]
    anelli = []
    for i, p in enumerate(linea):
        t = (Vector(linea[min(i + 1, len(linea) - 1)][:3]) - Vector(linea[max(i - 1, 0)][:3])).normalized()
        fianco = t.cross(Vector((1, 0, 0))).normalized()
        su = fianco.cross(t)
        a, c, r = p[3] / 2 - dentro, p[4] / 2 - dentro, 8 - min(dentro, 5)
        giro = [(s * a - s * r + r * u, z * c - z * r + r * w_) for s, z, pari in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3))
                for u, w_ in [[(1, 0), (0.707, 0.707), (0, 1)], [(0, 1), (-0.707, 0.707), (-1, 0)], [(-1, 0), (-0.707, -0.707), (0, -1)], [(0, -1), (0.707, -0.707), (1, 0)]][pari]]
        anelli.append([Vector(p[:3]) + fianco * u + su * v for u, v in giro])
    return pelle("longherone", anelli)


def traversa(q):
    """Profilo a U aperto verso il basso: si torce facilmente. Si allarga verso i longheroni."""
    m = q["larghezza_traversa"] / 2
    s = q["spessore_lamiera"]
    base = list(LineString([(30, -m), (-8, -m + 5), (-22, -m + 18), (-22, m - 18), (-8, m - 5), (30, m)]).buffer(s / 2, cap_style=2, join_style=1).simplify(0.05).exterior.coords)[:-1]
    fine, centro = LONGHERONE[0] - 50, -(q["carreggiata"] / 2 + 35.0)
    anelli = []
    for i in range(17):
        t = i / 16
        k = 1 + 0.28 * max(0.0, (t - 0.45) / 0.55) ** 2
        anelli.append([(14 + x * (1 + (k - 1) * 0.4), q["avanti_traversa"] + y * k, centro + (fine - centro) * t) for x, y in base])
    return pelle("traversa", anelli)


def crea(variante="nuovo"):
    q = quote(ID)
    s, xp, (ox, oy) = q["spessore_lamiera"], q["basso_piatto"], OCCHIO
    ogg = longherone(q)
    fondi(ogg, traversa(q))
    fondi(ogg, gira(cilindro((0, 0, -21), (0, 0, 21), q["diametro_occhio"] / 2 + 4.5, 72, 1)))
    for v in (1, -1):  # il braccio arriva di sbieco: lascia libere le facce della boccola
        sottrai(ogg, gira(cilindro((0, 0, 21.0 * v), (0, 0, 60.0 * v), 33, 72, 0.1)))
    # Piatto della molla: lamiera piana col bordo piegato in giu'.
    area = unary_union([Point(*MOLLA).buffer(q["raggio_piatto"], 32), box(-34, -170, 62, -125)]).convex_hull
    area = area.buffer(4).buffer(-4)
    fondi(ogg, fascia(area, "x", xp, xp + s))
    orlo = area.difference(area.buffer(-s))
    anello = estruso_anello(area, orlo, xp + s - 0.5, xp + 24)
    fondi(ogg, anello)
    fondi(ogg, cilindro((xp - 5, *MOLLA), (xp + 1, *MOLLA), 30, 64, 1.5))
    # Linguetta interna del bullone basso.
    lama = box(ox - 19, oy - 19, ox + 20, -20).buffer(-6).buffer(6)
    fondi(ogg, estruso("linguetta", list(lama.simplify(0.05).exterior.coords)[:-1], LINGUETTA - 5, LINGUETTA, 0.4))
    # Piastra del fuso e due fazzoletti verso il longherone.
    fondi(ogg, cilindro((0, 0, FLANGIA - 9), (0, 0, FLANGIA), 52, 96, 0.8))
    for y in (-36, 21):
        fondi(ogg, fascia_y([(-44, FLANGIA - 8.5), (-44, FLANGIA - 18), (58, -128), (66, -128), (66, FLANGIA - 8.5)], y, y + 5))
    sottrai(ogg, longherone(q, s))
    # Distanziale dentro il longherone: senza, stringendo il bullone la scatola si schiaccerebbe.
    fondi(ogg, cilindro((ox, oy, LONGHERONE[0] + 1), (ox, oy, LONGHERONE[1] - 1), 10, 48, 0.2))
    sottrai(ogg, cilindro((ox, oy, LINGUETTA - 20), (ox, oy, LONGHERONE[1] + 20), 6.25, 48, 0.1))
    sottrai(ogg, gira(cilindro((0, 0, -60), (0, 0, 60), q["diametro_occhio"] / 2, 144, 0.1)))
    uv_cubica(ogg, 90)
    if variante == "nuovo":
        vesti(ogg, materiale("vernice", (0.028, 0.029, 0.032), 0.1, 0.45))
    else:
        vesti(ogg, materiale("vernice", (0.2, 0.12, 0.08), 0.2, 0.9, immagine=ruggine("t_assale", (0.07, 0.065, 0.06), (0.33, 0.17, 0.10), 0.42, 511)))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


def estruso_anello(area, orlo, a0, a1):
    """Bordo del piatto: la sagoma piena meno quella interna."""
    fuori = fascia(area, "x", a0, a1)
    sottrai(fuori, fascia(area.difference(orlo), "x", a0 - 5, a1 + 5))
    return fuori


def fascia_y(punti, y0, y1):
    from shapely.geometry import Polygon
    return fascia(Polygon(punti), "y", y0, y1)


if __name__ == "__main__":
    genera(ID, crea)
