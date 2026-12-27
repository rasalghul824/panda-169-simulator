"""Pneumatico 205/60 R16 gonfio, montato sul cerchio. Stessa origine del cerchio, +Z = lato esterno.

Griglia (angolo x sezione): il battistrada e' scavato spostando i vertici, cosi' il fondo dei solchi non cambia con l'usura
e affiorano gli indicatori da 1,6 mm. Disegno inventato. Le scritte sul fianco le mette il gioco (strumenti/fianco.py).
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import MM, bmesh, bpy, materiale, rifinisci  # noqa: E402

ID = "pneumatico_ant"
TASSELLI = 78
SOLCHI = (-51.0, -17.5, 17.5, 51.0)
LARGO = 9.0
BORDO = 82.0  # meta' larghezza del battistrada


def sezione(q, m):
    """Mezzo contorno esterno e mezzo interno (r, z), dal tallone al centro. m = mezza larghezza del canale."""
    r, re, w = q["diametro_calettamento"] / 2, q["diametro_esterno"] / 2, q["larghezza_gonfio"] / 2
    fuori = [(r - 0.9, m - 17), (r + 0.25, m - 3), (r + 2.4, m - 1.1), (r + 6.2, m - 0.3), (r + 14.6, m + 0.7), (r + 18.1, m + 2.7), (r + 19.0, m + 8), (r + 24, m + 13), (r + 32, w - 5.5),
             (r + 44, w - 1.2), (r + 56, w), (r + 70, w - 0.9), (r + 86, w - 4.6), (r + 100, w - 10.5), (r + 109, w - 16), (re - 9, BORDO + 4.0), (re - 5.6, BORDO + 0.8)]
    dentro = [(r + 2.5, m - 17.5), (r + 9, m - 11), (r + 18, m - 4), (r + 30, w - 15), (r + 46, w - 8.5), (r + 64, w - 8), (r + 82, w - 12.5), (r + 96, w - 22), (r + 104, w - 34), (r + 108, 52), (r + 110, 26), (r + 110.6, 8)]
    return fuori, dentro


def cresta(q, z):
    """Raggio del battistrada nuovo: leggermente bombato."""
    return q["diametro_esterno"] / 2 - 5.2 * (abs(z) / BORDO) ** 2.8


def consumo(variante, z):
    t = min(abs(z) / BORDO, 1)
    return {"nuovo": 0.0, "consumato": 6.5, "bordi": 2 + 4.2 * max(0, (t - 0.35) / 0.4) ** 1.5 if t < 0.75 else 6.2,
            "centro": 6.2 if t < 0.25 else 2 + 4.2 * max(0, 1 - (t - 0.25) / 0.4) ** 1.5}[variante]


def griglia(q, variante):
    """Punti della sezione (z, dentro un solco?) e, per il battistrada, larghezza e tipo di scavo."""
    pieno = q["battistrada_nuovo"]
    zz = []
    for s in SOLCHI:
        zz += [(s - LARGO / 2, 0), (s - LARGO / 2 + 1.2, 1), (s + LARGO / 2 - 1.2, 1), (s + LARGO / 2, 0)]
    for z in (1.5, 8, 28, 40, 58.5, 59.5, 65, 71, 76, 79.5, BORDO):
        zz += [(z, 0), (-z, 0)]
    zz.sort()
    frazioni = [(0.0, 0), (0.04, 1), (0.20, 1), (0.24, 0), (0.60, 0), (0.62, 2), (0.65, 2), (0.67, 0)]
    angoli = [(2 * math.pi * (i + f) / TASSELLI, tacca, i) for i in range(TASSELLI) for f, tacca in frazioni]

    def raggio(z, solco, tacca, i):
        base = cresta(q, z)
        fondo = base - pieno
        if solco:
            return base - pieno + (q["battistrada_minimo"] if i % 13 == 0 else 0) if consumo(variante, z) < pieno - 1.7 or i % 13 else base - consumo(variante, z)
        su = base - consumo(variante, z)
        if tacca == 1 and abs(z) > 59:  # intagli della spalla, meno profondi dei solchi
            return min(su, fondo + 1.2)
        if tacca == 1 and 27 < abs(z) < 41 and i % 2 == 0:  # tacche nelle coste di mezzo
            return min(su, fondo + 2.6)
        if tacca == 2 and (abs(z) > 59 or abs(z) < 9):  # lamelle sottili
            return min(su, fondo + 3.0)
        return su

    return zz, angoli, raggio


def crea(variante="nuovo"):
    q, c = M.quote(ID), M.quote("cerchio_ant")
    et = c["campanatura_et"]
    zz, angoli, raggio = griglia(q, variante)
    fuori, dentro = sezione(q, c["larghezza_canale"] / 2)
    # Anello chiuso: battistrada da -z a +z, fianco esterno, tallone, interno, tallone, fianco interno.
    anello = [("b", z, s) for z, s in zz] + [("f", r, z) for r, z in fuori[::-1]] + [("i", r, z) for r, z in dentro]
    anello += [("i", r, -z) for r, z in dentro[::-1]] + [("f", r, -z) for r, z in fuori]
    passo = 2 * math.pi / TASSELLI

    def obliquo(z):
        """Gli intagli della spalla e le lamelle non vanno dritti: si inclinano e tornano."""
        a = abs(z)
        return passo * 0.55 * math.sin(math.pi * (a - 58.5) / (BORDO - 58.5)) ** 2 if a > 58.5 else 0.0

    n, m = len(anello), len(angoli)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    righe = []
    for a, tacca, i in angoli:
        riga = []
        for tipo, p1, p2 in anello:
            r, z = (raggio(p1, p2, tacca, i), p1) if tipo == "b" else (p1, p2)
            g = a + (obliquo(z) if tipo == "b" else 0.0)
            riga.append(bm.verts.new((r * math.cos(g) * MM, r * math.sin(g) * MM, (z - et) * MM)))
        righe.append(riga)
    for i in range(m):
        k = (i + 1) % m
        for j in range(n):
            l = (j + 1) % n
            f = bm.faces.new((righe[i][j], righe[k][j], righe[k][l], righe[i][l]))
            f.material_index = 1 if anello[j][0] == "f" and anello[l][0] == "f" else 0
            for loop, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, l), (i, l))):
                loop[uv].uv = ((angoli[ii][0] / (2 * math.pi) if ii < m else 1.0) * 36, jj / 4)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(ID)
    bm.to_mesh(mesh)
    bm.free()
    ogg = bpy.data.objects.new(ID, mesh)
    bpy.context.scene.collection.objects.link(ogg)
    ogg.data.materials.append(materiale("battistrada", (0.022, 0.022, 0.023), 0, 0.85))
    ogg.data.materials.append(materiale("fianco", (0.03, 0.03, 0.03), 0, 0.7))
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
