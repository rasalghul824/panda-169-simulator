"""Parapolvere del disco: una C di lamiera aperta verso la pinza. Nel sistema del disco: z=0 faccia interna del disco nuovo.

Una superficie sola con la sua grossezza: piano, settori rialzati, ribassi attorno alle viti, bordo girato verso il disco.
"""
import math
import sys
from pathlib import Path

import bpy
import bmesh
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import freno_ant as F  # noqa: E402
import minuteria as M  # noqa: E402
from comune import MM, chiudi, cilindro, materiale, rifinisci, sottrai, vesti  # noqa: E402

ID = "parapolvere_ant"
RIALZI = [(26, 54), (70, 98)]  # gradi dal lato opposto alla pinza, tutti e due i versi
ALTEZZA_RIALZO = 2.5
BORDO = 3.0                    # raggio del bordo girato
BOTTA = (-60.0, 134.0, 20.0)   # gradi, raggio e larghezza della piega che sfiora il disco


def liscio(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def quota(q, variante, s, r):
    """z a meta' lamiera nel punto (angolo s in gradi, raggio r)."""
    piano = -q["distanza_disco"] - q["spessore"] / 2 - ALTEZZA_RIALZO
    su = max(liscio((abs(s) - a) / 5) * liscio((b - abs(s)) / 5) for a, b in RIALZI)
    z = piano + ALTEZZA_RIALZO * su * liscio((r - 88) / 5) * liscio((152 - r) / 5)
    fondo = F.POSTI["parapolvere_z"] + q["spessore"] / 2
    a = math.radians(270 + s)
    x, y = r * math.cos(a), r * math.sin(a)
    for vx, vy in F.POSTI["viti_parapolvere"]:
        k = liscio((17 - math.hypot(x - vx, y - vy)) / 6)
        z += (fondo - z) * k
    if variante == "piegato":
        g, rb, w = BOTTA
        d = math.hypot((s - g) * math.pi / 180 * r, r - rb)
        z += (-0.55 - z) * math.exp(-(d / w) ** 2 * 1.6)
    return z


def superficie(q, variante, nt=44, ns=230):
    ri, re, mezza = q["raggio_interno"], q["raggio_esterno"], 180 - q["apertura"] / 2
    dritto, arco = re - BORDO - ri, BORDO * math.pi / 2
    lungo = dritto + arco + 3.0
    tondo = 13.0  # raggio delle due punte della C
    p = np.zeros((nt + 1, ns + 1, 3))
    for i in range(nt + 1):
        t = lungo * i / nt
        r = ri + min(t, dritto)
        su = 0.0
        if t > dritto:
            a = min(1.0, (t - dritto) / arco) * math.pi / 2
            r += BORDO * math.sin(a)
            su = BORDO * (1 - math.cos(a)) + max(0.0, t - dritto - arco)
        d = min(t, dritto - t if t < dritto else 0.0)  # vicino ai due bordi la punta si arrotonda
        taglio = tondo - math.sqrt(max(0.0, tondo ** 2 - max(0.0, tondo - d) ** 2))
        fine = mezza - math.degrees(taglio / r)
        for j in range(ns + 1):
            s = fine * (2 * j / ns - 1)
            a = math.radians(270 + s)
            p[i, j] = (r * math.cos(a), r * math.sin(a), quota(q, variante, s, min(r, re - BORDO)) + su)
    return p


def crea(variante="nuovo"):
    q = M.quote(ID)
    p = superficie(q, variante)
    du, dv = np.gradient(p, axis=0), np.gradient(p, axis=1)
    n = np.cross(du, dv)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    h = q["spessore"] / 2
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    fogli = [[[bm.verts.new(c * MM) for c in riga] for riga in p + k * h * n] for k in (-1, 1)]
    a, b = fogli
    nt, ns = p.shape[0] - 1, p.shape[1] - 1
    for i in range(nt):
        for j in range(ns):
            bm.faces.new((a[i][j], a[i + 1][j], a[i + 1][j + 1], a[i][j + 1]))
            bm.faces.new((b[i][j], b[i][j + 1], b[i + 1][j + 1], b[i + 1][j]))
    giro = [(0, j) for j in range(ns)] + [(i, ns) for i in range(nt)] + [(nt, j) for j in range(ns, 0, -1)] + [(i, 0) for i in range(nt, 0, -1)]
    for (i, j), (k, l) in zip(giro, giro[1:] + giro[:1]):
        bm.faces.new((a[i][j], a[k][l], b[k][l], b[i][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        for loop in f.loops:
            loop[uv].uv = (loop.vert.co.x * 50, loop.vert.co.y * 50)
    mesh = bpy.data.meshes.new(ID)
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(ID, mesh)
    bpy.context.scene.collection.objects.link(o)
    for x, y in F.POSTI["viti_parapolvere"]:
        sottrai(o, cilindro((x, y, -20), (x, y, 5), 3.4, 32, 0.1))
    vesti(o, materiale("vernice", (0.02, 0.02, 0.022) if variante == "nuovo" else (0.16, 0.09, 0.05), 0.0, 0.45))
    chiudi(o)
    rifinisci(o, 40)
    return o


if __name__ == "__main__":
    M.genera(ID, crea)
