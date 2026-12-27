"""Strumenti elettronici: multimetro, oscilloscopio, scanner e pinza amperometrica. Visti di fronte (x a destra, y in alto, z verso chi guarda), appoggiati su z 0.

Schermi, tasti e manopola stanno alle misure di game/dati/strumenti.json, le stesse che usa il gioco per metterci sopra immagini e dita. Li esporta blender/attrezzi.py dentro attrezzi.glb.
Forme inventate: nessun modello in commercio.
"""
import json
import math

from comune import MM, RADICE, cilindro, estruso, posa, rettangolo, rientra, sottrai, tornito

import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Euler, Vector  # noqa: E402

D = json.loads((RADICE / "game/dati/strumenti.json").read_text(encoding="utf-8"))["apparecchi"]


def liscia(punti, n=8, chiuso=False):
    """Curva che passa per tutti i punti (Catmull-Rom)."""
    p = [Vector(x) for x in punti]
    m = len(p)
    out = []
    for i in range(m if chiuso else m - 1):
        a, b, c, d = (p[(i + k) % m] if chiuso else p[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2))
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not chiuso:
        out.append(p[-1])
    return [tuple(x) for x in out]


def tubo(punti, raggi, seg=24, schiaccia=1.0, lobi=0, fondo=0.0, normale=None):
    """Solido lungo una curva, col raggio che cambia: manici e impugnature. schiaccia = z/larghezza; lobi e fondo = scanalature. normale = per le curve piane che girano su se stesse (ganci): senza, la pelle si torce."""
    p = [Vector(x) for x in punti]
    n = len(p)
    r = [raggi[min(int(i * (len(raggi) - 1) / (n - 1)), len(raggi) - 2)] * (1 - (i * (len(raggi) - 1) / (n - 1)) % 1) + raggi[min(int(i * (len(raggi) - 1) / (n - 1)) + 1, len(raggi) - 1)] * ((i * (len(raggi) - 1) / (n - 1)) % 1) for i in range(n - 1)] + [raggi[-1]]
    bm = bmesh.new()
    giri = []
    for i in range(n):
        t = (p[min(i + 1, n - 1)] - p[max(i - 1, 0)]).normalized()
        su = Vector(normale) if normale else Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        u = su.cross(t).normalized()
        w = t.cross(u)
        giri.append([bm.verts.new((p[i] + (u * math.cos(a) + w * math.sin(a) * schiaccia) * r[i] * (1 - fondo * (0.5 - 0.5 * math.cos(lobi * a)) if lobi else 1)) * MM) for a in (2 * math.pi * k / seg for k in range(seg))])
    for a, b in zip(giri, giri[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bm.faces.new(giri[0][::-1])
    bm.faces.new(giri[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("tubo")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("tubo", me)
    bpy.context.collection.objects.link(o)
    return o


def stondato(x0, x1, y0, y1, r, n=7):
    """Rettangolo con gli angoli tondi."""
    out = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        out += [(cx + r * math.cos(math.radians(a0 + 90 * k / n)), cy + r * math.sin(math.radians(a0 + 90 * k / n))) for k in range(n + 1)]
    return out


def cornice(fuori, dentro, z0, z1, smusso):
    o = estruso("cornice", fuori, z0, z1, smusso)
    sottrai(o, estruso("luce", dentro, z0 - 5, z1 + 5))
    return o


def _tasti(m, d, z, alto=2.2):
    out = []
    for x, y, l, a, _ in d["tasti"].values():
        q = stondato(x - l / 2, x + l / 2, y - a / 2, y + a / 2, min(l, a) * 0.28, 5)
        out.append(m(estruso("tasto", q, z - 2, z + alto, 0.9), "gomma"))
    return out


def _schermo(m, d, z):
    """Vetro incassato, con una cornice nera attorno."""
    x0, x1, y0, y1 = d["schermo"]
    return [m(estruso("vetro", rettangolo(x0 - 1, x1 + 1, y0 - 1, y1 + 1), z - 1.5, z), "schermo")]


def multimetro(m):
    d = D["multimetro"]
    L, H = d["largo"] - 6, d["alto"] - 6
    out = [m(cornice(stondato(-L / 2, L / 2, -H / 2, H / 2, 17), stondato(-L / 2 + 6, L / 2 - 6, -H / 2 + 6, H / 2 - 6, 12), 0, 46, 5), "arancio")]
    for s in (-1, 1):     # la gomma e' zigrinata dove la prende la mano
        for k in range(9):
            y = -52 + k * 7
            out.append(m(estruso("riga", stondato(s * L / 2 - 1.6, s * L / 2 + 1.6, y - 1.6, y + 1.6, 1.4, 3), 8, 38, 1.2), "arancio"))
    corpo = estruso("corpo", stondato(-L / 2 + 5.8, L / 2 - 5.8, -H / 2 + 5.8, H / 2 - 5.8, 12), 2, 41, 2)
    x0, x1, y0, y1 = d["schermo"]
    sottrai(corpo, estruso("incasso", stondato(x0 - 3, x1 + 3, y0 - 3, y1 + 3, 3, 4), 38.5, 60))
    for x, y in d["boccole"]:
        sottrai(corpo, cilindro((x, y, 25), (x, y, 60), 5.4, 32, 0))
    out.append(m(corpo, "nero"))
    out += _schermo(m, d, 39.6)
    out += _tasti(m, d, 41)
    cx, cy, r = d["manopola"]
    out.append(m(posa(tornito("ghiera", [(r + 1, 40), (r + 3.4, 40), (r + 3, 42), (r + 1.4, 42)], 64), (cx, cy, 0)), "grigio"))
    for i, (x, y) in enumerate(d["boccole"]):
        out.append(m(posa(tornito("boccola", [(3.1, 27), (5.2, 27), (5.2, 41.6), (4.4, 42.6), (3.1, 42.6)], 36), (x, y, 0)), "grigio" if i == 1 else "rosso"))
        out.append(m(posa(tornito("contatto", [(1.9, 27), (3.0, 27), (3.0, 38), (1.9, 38)], 28), (x, y, 0)), "ottone"))
    return out


def manopola(m):
    cx, cy, r = D["multimetro"]["manopola"]
    n = 72
    zigrino = [((r - 1.6 + 0.7 * (k % 2)) * math.cos(2 * math.pi * k / n), (r - 1.6 + 0.7 * (k % 2)) * math.sin(2 * math.pi * k / n)) for k in range(n)]
    presa = liscia([(-6, -r + 3), (-7.5, 0), (-5, r - 6), (0, r - 1.5), (5, r - 6), (7.5, 0), (6, -r + 3), (0, -r + 1.5)], 6, True)
    return [m(posa(estruso("disco", zigrino, 40.5, 45, 0.8), (cx, cy, 0)), "nero"), m(posa(estruso("presa", [p[:2] for p in presa], 44, 56, 2.2), (cx, cy, 0)), "nero"),
            m(posa(estruso("indice", [(-1.2, r - 14), (1.2, r - 14), (1.2, r - 4), (-1.2, r - 4)], 55, 56.6), (cx, cy, 0)), "bianco")]


def cavi(m):
    """Puntali arrotolati accanto al multimetro, per il carrello."""
    out = []
    for x, colore, k in ((0, "nero", 1), (27, "rosso", -1)):
        out.append(m(tubo(liscia([(x, -76, 50), (x, -76, 62), (x + 6 * k, -96, 56), (x + 24 * k, -120, 20), (70 + 6 * k, -90, 4), (76, 0, 4), (70 - 6 * k, 60, 4), (62, 96, 5)], 10), [2.1] * 3, 12), "gomma" if colore == "nero" else colore))
        out.append(m(cilindro((x, -76, 41), (x, -76, 60), 5, 24, 1), colore))
        a, b = Vector((62, 96, 6)), Vector((62 - 74, 112 + 9 * k, 6))
        v = (b - a).normalized()
        out.append(m(tubo([a, a + v * 6, a + v * 40, a + v * 50, a + v * 54, a + v * 70], [3.2, 4.6, 4.2, 4.6, 6.6, 3.0], 20), colore))
        out.append(m(cilindro(a + v * 69, a + v * 88, 1.0, 12, 0.3), "cromo"))
    return out


def oscilloscopio(m):
    d = D["oscilloscopio"]
    L, H = d["largo"], 204
    corpo = estruso("corpo", stondato(-L / 2 + 5, L / 2 - 5, -H / 2 + 5, H / 2 - 5, 16), 0, 52, 4)
    x0, x1, y0, y1 = d["schermo"]
    sottrai(corpo, estruso("incasso", stondato(x0 - 4, x1 + 4, y0 - 4, y1 + 4, 4, 4), 48, 70))
    out = [m(corpo, "nero"), *_schermo(m, d, 49.4), *_tasti(m, d, 52)]
    for sx in (-1, 1):       # paracolpi di gomma ai quattro angoli
        for sy in (-1, 1):
            x, y = sx * L / 2, sy * H / 2
            g = estruso("angolo", stondato(min(x, x - sx * 46), max(x, x - sx * 46), min(y, y - sy * 40), max(y, y - sy * 40), 15), -1, 56, 5)
            sottrai(g, estruso("via", stondato(min(x - sx * 9, x - sx * 80), max(x - sx * 9, x - sx * 80), min(y - sy * 9, y - sy * 80), max(y - sy * 9, y - sy * 80), 10), 53, 80))
            out.append(m(g, "blu"))
    for k, colore in enumerate(("giallo", "blu", "rosso", "grigio")):       # prese per le sonde, in alto
        x = -96 + k * 46
        out.append(m(posa(tornito("presa", [(3, 0), (7, 0), (7, 9), (5.4, 9.5), (5.4, 13), (3, 13)], 32), (x, H / 2 - 6, 26), Euler((math.radians(-90), 0, 0))), "cromo"))
        out.append(m(posa(tornito("anello", [(7.1, 0), (9.4, 0), (9.4, 8), (7.1, 8)], 32), (x, H / 2 - 6, 26), Euler((math.radians(-90), 0, 0))), colore))
    return out


def scanner(m):
    d = D["scanner"]
    L, H = d["largo"], d["alto"]
    fuori = stondato(-L / 2, L / 2, -H / 2, H / 2, 24, 9)
    out = [m(cornice(fuori, stondato(-L / 2 + 8, L / 2 - 8, -H / 2 + 8, H / 2 - 8, 17, 9), 0, 32, 6), "rosso")]
    corpo = estruso("corpo", stondato(-L / 2 + 7.8, L / 2 - 7.8, -H / 2 + 7.8, H / 2 - 7.8, 17, 9), 2, 28, 1.5)
    x0, x1, y0, y1 = d["schermo"]
    sottrai(corpo, estruso("incasso", stondato(x0 - 2.5, x1 + 2.5, y0 - 2.5, y1 + 2.5, 3, 4), 25.6, 50))
    out += [m(corpo, "nero"), *_schermo(m, d, 26.6), *_tasti(m, d, 28, 1.6)]
    for s in (-1, 1):
        for k in range(7):
            y = -24 + k * 8
            out.append(m(estruso("riga", stondato(s * (L / 2 - 6) - 3.5, s * (L / 2 - 6) + 3.5, y - 2, y + 2, 1.8, 4), 28, 33.4, 1.4), "rosso"))
    return out


def pinza_amperometrica(m):
    """Coricata: ganasce a sinistra, manico a destra."""
    out = []
    for s in (-1, 1):
        a = [(math.cos(math.radians(t)), s * math.sin(math.radians(t))) for t in range(4, 179, 7)]
        c = [(x * 38 - 46, y * 38) for x, y in a] + [(x * 24 - 46, y * 24) for x, y in reversed(a)]
        out.append(m(estruso("ganascia", c, 8, 30, 3), "rosso"))
    out.append(m(estruso("corpo", [p[:2] for p in liscia([(-14, 0), (-10, 26), (10, 33), (40, 30), (110, 26), (150, 24), (160, 0), (150, -24), (110, -26), (40, -30), (10, -33), (-10, -26)], 5, True)], 0, 36, 6), "nero"))
    out.append(m(estruso("vetro", stondato(84, 134, -15, 15, 2, 3), 34, 36.4), "schermo"))
    out.append(m(posa(tornito("ghiera", [(0, 34), (15, 34), (14, 41), (0, 41)], 48), (52, 0, 0)), "grigio"))
    out.append(m(estruso("presa", [(40, -3), (64, -3), (64, 3), (40, 3)], 40, 45, 1.2), "grigio"))
    out.append(m(tubo(liscia([(12, 34, 16), (4, 42, 16), (18, 46, 16), (34, 38, 16)], 6), [5, 6, 5], 16), "rosso"))
    return out
