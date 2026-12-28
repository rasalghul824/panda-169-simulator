"""Tampone di fine corsa: sta nella tazza del supporto e scende verso il cappello. z=0 = spallamento dello stelo."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import bpy  # noqa: E402
import bmesh  # noqa: E402
import minuteria as M  # noqa: E402
import supporto_ammortizzatore_ant as SU  # noqa: E402
from comune import chiudi, grana, materiale, rifinisci, sottrai, tornito, vesti  # noqa: E402

ID = "tampone_ant"
CIMA = SU.SOFFITTO - 0.05


def rottura(z, fondo):
    """Utensile con la faccia alta irregolare: la parte bassa del tampone si e' persa."""
    n = 28
    bm = bmesh.new()
    su = [bm.verts.new((0.06 * math.cos(2 * math.pi * i / n), 0.06 * math.sin(2 * math.pi * i / n), (z - 9 * abs(math.sin(i * 2.4))) * 0.001)) for i in range(n)]
    giu = [bm.verts.new((v.co.x, v.co.y, fondo * 0.001)) for v in su]
    c, d = bm.verts.new((0, 0, (z - 5) * 0.001)), bm.verts.new((0, 0, fondo * 0.001))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((su[i], su[j], c))
        bm.faces.new((giu[j], giu[i], d))
        bm.faces.new((su[j], su[i], giu[i], giu[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new("rottura")
    bm.to_mesh(m)
    bm.free()
    u = bpy.data.objects.new("rottura", m)
    bpy.context.scene.collection.objects.link(u)
    return u


def crea(variante="nuovo"):
    q = M.quote(ID)
    ri, re, fine = q["diametro_interno"] / 2, q["diametro_esterno"] / 2, CIMA - q["lunghezza"]
    ogg = tornito(ID, [(ri, CIMA), (re - 1.5, CIMA), (re, CIMA - 1.5), (re, CIMA - 30), (re - 7, CIMA - 35), (re - 7, CIMA - 38), (re - 2, CIMA - 44), (re - 3, CIMA - 55), (re - 10, CIMA - 60), (re - 10, CIMA - 63),
                       (re - 7, CIMA - 69), (re - 9, fine + 5), (ri + 5, fine), (ri + 1, fine), (ri, fine + 1), (ri, CIMA - 62), (ri + 3, CIMA - 57), (ri + 3, CIMA - 53), (ri, CIMA - 47)], 96)
    vecchio = variante != "nuovo"
    if vecchio:
        sottrai(ogg, rottura(CIMA - 46, fine - 20))
    vesti(ogg, materiale("poliuretano", (0.2, 0.1, 0.05), 0, 0.85, immagine=grana("t_tampone_" + variante, (0.14, 0.08, 0.05) if vecchio else (0.62, 0.52, 0.30), 0.12, 191)))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
