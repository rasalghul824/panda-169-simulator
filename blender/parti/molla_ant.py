"""Molla anteriore. Asse Z = stelo, z=0 = piano d'appoggio inferiore, +X = lato ruota.

Forma base = libera; forma chiave "compressa" = stretta al banco. In mezzo il gioco interpola.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import MODELLI, carica, materiale, rifinisci, ruggine, scena_vuota, uv_cubica, vesti  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402  dopo bpy
from mathutils import Vector  # noqa: E402

ID = "molla_ant"
INIZIO = 93.0   # gradi: la punta bassa sta contro il fermo del piattello
ROTTO = 0.65    # giri che mancano in basso nella molla spezzata
PASSI, LATI = 48, 20  # per giro, attorno al filo


def dolce(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def asse(q, giro, lunghezza):
    """Centro del filo in mm dopo un certo numero di giri, con la molla lunga `lunghezza`."""
    n, a, d = q["spire"], q["spire_appoggio"], q["diametro_filo"]
    corsa = lunghezza - d
    # Spire d'appoggio piatte e raccordate: la pendenza sale e scende in 0,2 giri.
    m = 0.2
    def salita(g):
        g = min(max(g, a), n - a) - a
        t = n - 2 * a
        if g < m:
            return g * g / (2 * m)
        if g > t - m:
            return t - m - (t - g) ** 2 / (2 * m)
        return g - m / 2
    z = d / 2 + corsa * salita(giro) / salita(n)
    basso, alto = (q["diametro_esterno"] - d) / 2, (q["diametro_esterno_alto"] - d) / 2
    r = basso + (alto - basso) * dolce((giro - (n - 1.7)) / 1.1)
    t = min(max((giro - a) / (n - 2 * a), 0), 1)  # il centro si sposta solo lungo le spire attive
    c = q["inclinazione_asse"] * (1 - t)
    w = math.radians(INIZIO + 360 * giro)
    return Vector((c + r * math.cos(w), r * math.sin(w), z))


def filo_elicoidale(q, lunghezza, da=0.0):
    """Vertici ad anelli attorno all'asse del filo, con punte tagliate dritte."""
    tot = q["spire"] - da
    n = round(tot * PASSI)
    anelli = []
    for i in range(n + 1):
        g = da + tot * i / n
        c = asse(q, g, lunghezza)
        t = (asse(q, min(g + 0.002, q["spire"]), lunghezza) - asse(q, max(g - 0.002, 0), lunghezza)).normalized()
        w = math.radians(INIZIO + 360 * g)
        x = Vector((math.cos(w), math.sin(w), 0))
        x = (x - t * x.dot(t)).normalized()
        y = t.cross(x)
        r = q["diametro_filo"] / 2
        anelli.append([c + (x * math.cos(2 * math.pi * k / LATI) + y * math.sin(2 * math.pi * k / LATI)) * r for k in range(LATI)])
    return anelli


def crea(variante="nuova", id_=ID):
    q = {k: v["valore"] for k, v in carica(id_)["quote"].items()}
    da = ROTTO if variante == "spezzata" else 0.0
    libera, stretta = (filo_elicoidale(q, q[k], da) for k in ("lunghezza_libera", "lunghezza_banco"))
    bm = bmesh.new()
    v = [[bm.verts.new(p * 0.001) for p in a] for a in libera]
    bm.faces.new(v[0])
    bm.faces.new(v[-1])
    for a, b in zip(v, v[1:]):
        for k in range(LATI):
            bm.faces.new((a[k], a[(k + 1) % LATI], b[(k + 1) % LATI], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(id_)
    bm.to_mesh(mesh)
    bm.free()
    ogg = bpy.data.objects.new(id_, mesh)
    bpy.context.scene.collection.objects.link(ogg)
    uv_cubica(ogg, 40)
    if variante == "nuova":
        vesti(ogg, materiale("vernice", (0.02, 0.02, 0.022), 0.0, 0.35))
    else:
        vesti(ogg, materiale("vernice", (0.1, 0.09, 0.08), 0.1, 0.8, immagine=ruggine("t_molla", (0.05, 0.05, 0.05), (0.33, 0.17, 0.09), 0.4, 151)))
    rifinisci(ogg, 35)
    ogg.shape_key_add(name="Base")
    chiave = ogg.shape_key_add(name="compressa")
    for i, p in enumerate(p for a in stretta for p in a):
        chiave.data[i].co = p * 0.001
    chiave.value = 0.0
    return ogg


def genera(id_=ID):
    for variante in carica(id_)["varianti"]:
        scena_vuota()
        ogg = crea(variante, id_)
        bpy.ops.object.select_all(action="DESELECT")
        ogg.select_set(True)
        percorso = MODELLI / f"{id_}_{variante}.glb"
        # Come comune.esporta, ma export_apply cancellerebbe la forma chiave.
        bpy.ops.export_scene.gltf(filepath=str(percorso), use_selection=True, export_apply=False, export_morph=True, export_morph_normal=True)
        print("creato", percorso)


if __name__ == "__main__":
    genera()
