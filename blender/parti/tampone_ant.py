"""Tampone di fine corsa con la coppa in plastica. z=0 = spallamento dello stelo, il tampone va verso -Z."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import carica, chiudi, esporta, grana, materiale, rifinisci, scena_vuota, sottrai, tornito, unisci, vesti  # noqa: E402

ID = "tampone_ant"
CIMA = -26.2  # il tampone sta dentro la coppa


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    ri, re, rg, rk = q["diametro_interno"] / 2, q["diametro_esterno"] / 2, q["diametro_gola_cuffia"] / 2, q["diametro_coppa"] / 2
    zg, zf, zk = CIMA - q["distanza_gola_cuffia"], CIMA - q["lunghezza"], -q["altezza_coppa"]
    coppa = tornito("coppa", [(ri + 0.2, -0.05), (14, -0.05), (14, -4.8), (18, -5.3), (24, -30), (rk, -38), (rk, zk), (rk - 2, zk), (re + 0.6, -32), (re + 0.2, CIMA + 0.1), (ri + 0.2, CIMA + 0.1)], 96)
    tampone = tornito("tampone", [(ri, CIMA), (re - 1, CIMA), (re, CIMA - 1), (re, -50), (rg + 1, -54), (rg + 1, -57), (re, -61), (re, zg + 2), (rg, zg + 0.5), (rg, zg - 4.2), (re, zg - 6),
                                  (re, zg - 15), (rg - 1, zg - 20), (rg + 1.5, zg - 27), (rg - 1.5, zf + 8), (14, zf), (ri, zf)], 96)
    if variante == "sbriciolato":  # la parte bassa e' persa: rottura irregolare, sotto la gola della cuffia
        n = 28
        bordo = [(60 * math.cos(2 * math.pi * i / n), 60 * math.sin(2 * math.pi * i / n)) for i in range(n)]
        import bmesh
        import bpy
        bm = bmesh.new()
        alto = [zg - 12 - 9 * abs(math.sin(i * 2.4)) for i in range(n)]
        su = [bm.verts.new((x * 0.001, y * 0.001, z * 0.001)) for (x, y), z in zip(bordo, alto)]
        giu = [bm.verts.new((x * 0.001, y * 0.001, (zf - 20) * 0.001)) for x, y in bordo]
        c, d = bm.verts.new((0, 0, (zg - 17) * 0.001)), bm.verts.new((0, 0, (zf - 20) * 0.001))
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
        sottrai(tampone, u)
    vecchio = variante != "nuovo"
    vesti(tampone, materiale("poliuretano", (0.2, 0.1, 0.05), 0, 0.85, immagine=grana("t_tampone_" + variante, (0.14, 0.08, 0.05) if vecchio else (0.30, 0.17, 0.07), 0.12, 191)))
    vesti(coppa, materiale("plastica", (0.42, 0.40, 0.34) if vecchio else (0.80, 0.79, 0.74), 0, 0.5))
    for o in (tampone, coppa):
        chiudi(o)
    ogg = unisci([tampone, coppa], ID)
    rifinisci(ogg, 35)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
