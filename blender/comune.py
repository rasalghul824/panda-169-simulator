"""Funzioni condivise per generare i pezzi. Le quote sono in mm, le mesh in metri."""
import json
import math
from pathlib import Path

import bpy  # prima di bmesh: e' bpy che lo rende disponibile
import bmesh
import numpy as np

RADICE = Path(__file__).resolve().parent.parent
DATI = RADICE / "game" / "dati" / "parti"
MODELLI = RADICE / "game" / "modelli"
MM = 0.001


def carica(id_parte):
    return json.loads((DATI / f"{id_parte}.json").read_text(encoding="utf-8"))


def scena_vuota():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def arco(cr, cz, raggio, da, a, passi=5):
    """Punti di un raccordo nel piano (r, z). Angoli in gradi."""
    return [(cr + raggio * math.cos(math.radians(da + (a - da) * i / passi)),
             cz + raggio * math.sin(math.radians(da + (a - da) * i / passi))) for i in range(passi + 1)]


def tornito(nome, profilo, segmenti, materiale_di=None):
    """Solido di rivoluzione attorno a Z da un profilo chiuso [(r, z)] in mm.

    materiale_di(r, z) riceve il punto medio del lato e restituisce l'indice materiale.
    UV: u = giri, v = lunghezza lungo il profilo (10 mm = 1), per i segni di tornitura.
    """
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    n = len(profilo)
    poli = {i: bm.verts.new((0, 0, z * MM)) for i, (r, z) in enumerate(profilo) if r == 0}
    anelli = [[poli.get(i) or bm.verts.new((r * MM * math.cos(2 * math.pi * s / segmenti),
                                            r * MM * math.sin(2 * math.pi * s / segmenti), z * MM))
               for i, (r, z) in enumerate(profilo)] for s in range(segmenti)]
    lung = [0.0]
    for i in range(n):
        lung.append(lung[-1] + math.dist(profilo[i], profilo[(i + 1) % n]) / 10)
    for s in range(segmenti):
        t = (s + 1) % segmenti
        for i in range(n):
            j = (i + 1) % n
            if i in poli and j in poli:
                continue  # lato sull'asse: nessuna superficie
            angoli = {}  # sull'asse due vertici coincidono: la faccia diventa un triangolo
            for vert, coord in ((anelli[s][i], (s, i)), (anelli[t][i], (s + 1, i)),
                                (anelli[t][j], (s + 1, i + 1)), (anelli[s][j], (s, i + 1))):
                angoli.setdefault(vert, coord)
            f = bm.faces.new(angoli)
            for loop, (u, v) in zip(f.loops, angoli.values()):
                loop[uv].uv = (u / segmenti, lung[v])
            if materiale_di:
                a, b = profilo[i], profilo[j]
                f.material_index = materiale_di((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(nome)
    bm.to_mesh(mesh)
    bm.free()
    ogg = bpy.data.objects.new(nome, mesh)
    bpy.context.scene.collection.objects.link(ogg)
    return ogg


def fresa(diametro, z0, z1, smusso, segmenti=48):
    """Utensile che apre un foro passante tra z0 e z1 e smussa i due bordi."""
    r, e = diametro / 2, 1.0
    return tornito("fresa", [(0, z0 - e), (r + smusso + e, z0 - e), (r, z0 + smusso), (r, z1 - smusso),
                             (r + smusso + e, z1 + e), (0, z1 + e)], segmenti)


def sottrai(ogg, utensile):
    mod = ogg.modifiers.new("foro", "BOOLEAN")
    mod.operation, mod.solver, mod.object = "DIFFERENCE", "EXACT", utensile
    bpy.context.view_layer.objects.active = ogg
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(utensile, do_unlink=True)
    bm = bmesh.new()
    bm.from_mesh(ogg.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bm.to_mesh(ogg.data)
    bm.free()


def normale_tornitura(nome, forza, seme):
    """Normal map con le righe concentriche lasciate dall'utensile del tornio."""
    h = 512
    rng = np.random.default_rng(seme)
    rilievo = 0.6 * np.sin(np.arange(h) * 2 * np.pi * 32 / h) + rng.normal(0, 0.7, h)
    d = (np.roll(rilievo, -1) - np.roll(rilievo, 1)) * forza
    norma = np.sqrt(d ** 2 + 1)
    px = np.ones((h, 4, 4), np.float32)
    px[..., 0] = 0.5
    px[..., 1] = (-d / norma * 0.5 + 0.5)[:, None]
    px[..., 2] = (1 / norma * 0.5 + 0.5)[:, None]
    img = bpy.data.images.new(nome, 4, h)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def materiale(nome, colore, metallo, ruvidita, normale=None):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*colore, 1)
    p.inputs["Metallic"].default_value = metallo
    p.inputs["Roughness"].default_value = ruvidita
    if normale:
        tex = m.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = normale
        nm = m.node_tree.nodes.new("ShaderNodeNormalMap")
        m.node_tree.links.new(tex.outputs["Color"], nm.inputs["Color"])
        m.node_tree.links.new(nm.outputs["Normal"], p.inputs["Normal"])
    return m


def rifinisci(ogg, angolo=30):
    bpy.ops.object.select_all(action="DESELECT")
    ogg.select_set(True)
    bpy.context.view_layer.objects.active = ogg
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angolo))


def esporta(ogg, nome_file):
    MODELLI.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    ogg.select_set(True)
    percorso = MODELLI / nome_file
    bpy.ops.export_scene.gltf(filepath=str(percorso), use_selection=True, export_apply=True, export_tangents=True)
    return percorso
