"""Parapolvere posteriore: lamiera stretta tra mozzo e asse, con un anello chiuso attorno al mozzo e l'apertura verso la pinza. Nel sistema del disco (blender/freno_post.py).

Una sagoma piana riempita di triangoli, poi piegata: quota(x, y) dice a che altezza sta la lamiera in ogni punto.
"""
import math
import sys
from pathlib import Path

import bpy
import bmesh
import numpy as np
from scipy.spatial import Delaunay
from shapely import contains_xy
from shapely.geometry import Point, Polygon

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import freno_post as R  # noqa: E402
import minuteria as M  # noqa: E402
from comune import MM, chiudi, materiale, rifinisci, vesti  # noqa: E402

ID = "parapolvere_post"
ANELLO = 73.0                        # fin qui la lamiera e' un anello intero
RIALZI = [(-150, -112), (-96, -84), (-68, -30)]  # gradi: settori stampati
FORO_VITE = 6.8


def liscio(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def sagoma(q):
    mezza = math.radians(q["apertura"] / 2)
    lontano = 260
    cono = Polygon([(0, 0), (lontano * math.tan(mezza), lontano), (-lontano * math.tan(mezza), lontano)])
    c = Point(0, 0).buffer(q["raggio_esterno"], 180).difference(cono)
    c = c.buffer(-13, 32).buffer(13, 32)                      # punte tonde
    c = c.union(Point(0, 0).buffer(ANELLO, 96).difference(cono.intersection(Point(0, 0).buffer(300).difference(Point(0, 0).buffer(56, 64)))))
    for g in R.angoli_viti_mozzo():
        c = c.union(Point(*R.giro(M.quote("mozzo_post")["raggio_viti"], g)).buffer(13, 32))
    c = c.buffer(5, 24).buffer(-10, 24).buffer(5, 24)
    c = max(c.geoms, key=lambda x: x.area) if c.geom_type == "MultiPolygon" else c
    c = c.difference(Point(0, 0).buffer(q["raggio_interno"], 96))
    for g in R.angoli_viti_mozzo():
        c = c.difference(Point(*R.giro(M.quote("mozzo_post")["raggio_viti"], g)).buffer(FORO_VITE, 20))
    return c


def quota(q, x, y, bordo):
    """z della faccia verso l'auto. bordo = distanza dal contorno di fuori."""
    r, a = np.hypot(x, y), np.degrees(np.arctan2(y, x))
    z0, z1 = M.quote("attacco_post")["faccia_mozzo"], -q["distanza_disco"] - q["spessore"] - 2.6
    z = z0 + (z1 - z0) * liscio((r - 76) / 14)
    for g0, g1 in RIALZI:
        z = z + 2.6 * liscio((a - g0) / 5) * liscio((g1 - a) / 5) * liscio((r - 90) / 5) * liscio((130 - r) / 5)
    lontano = liscio((r - 84) / 10)
    return z + 3.6 * liscio((4.0 - bordo) / 4.0) * lontano    # bordo girato verso il disco


def crea(variante="nuovo"):
    q = M.quote(ID)
    c = sagoma(q)
    passo = 2.6
    linee = [c.exterior, *c.interiors]
    bordi = [np.array([ln.interpolate(k * ln.length / n).coords[0] for k in range(n)]) for ln in linee for n in [max(24, int(ln.length / 1.7))]]
    x0, y0, x1, y1 = c.bounds
    griglia = np.array([(x + (j % 2) * passo / 2, y) for j, y in enumerate(np.arange(y0, y1, passo * 0.866)) for x in np.arange(x0, x1, passo)])
    dentro = c.buffer(-1.2)
    p = np.vstack([*bordi, griglia[contains_xy(dentro, griglia[:, 0], griglia[:, 1])]])
    t = Delaunay(p).simplices
    m = p[t].mean(1)
    t = t[contains_xy(c.buffer(0.02), m[:, 0], m[:, 1])]
    d1, d2 = p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]
    area = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    t[area < 0] = t[area < 0][:, ::-1]
    t = t[np.abs(area) > 1e-3]
    fuori = Polygon(c.exterior)
    bordo = np.array([fuori.exterior.distance(Point(*k)) for k in p])
    z = quota(q, p[:, 0], p[:, 1], bordo)
    # la grossezza si da' lungo la normale, o il bordo girato verrebbe sottile
    f = np.column_stack([p, z])
    n = np.zeros_like(f)
    nf = np.cross(f[t[:, 1]] - f[t[:, 0]], f[t[:, 2]] - f[t[:, 0]])
    for k in range(3):
        np.add.at(n, t[:, k], nf)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    g = f + n * q["spessore"]
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    a, b = ([bm.verts.new(v * MM) for v in s] for s in (f, g))
    usi = {}
    for tri in t:
        bm.faces.new([a[i] for i in tri[::-1]])
        bm.faces.new([b[i] for i in tri])
        for i in range(3):
            usi[(tri[i], tri[(i + 1) % 3])] = 1
    for i, j in usi:
        if (j, i) not in usi:
            bm.faces.new((a[i], a[j], b[j], b[i]))
    for v in [v for v in bm.verts if not v.link_faces]:
        bm.verts.remove(v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for x in bm.faces:
        for loop in x.loops:
            loop[uv].uv = (loop.vert.co.x * 50, loop.vert.co.y * 50)
    mesh = bpy.data.meshes.new(ID)
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(ID, mesh)
    bpy.context.scene.collection.objects.link(o)
    vesti(o, materiale("vernice", (0.02, 0.02, 0.022) if variante == "nuovo" else (0.16, 0.09, 0.05), 0.0, 0.45))
    chiudi(o)
    rifinisci(o, 40)
    return o


if __name__ == "__main__":
    M.genera(ID, crea)
