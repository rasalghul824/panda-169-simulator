"""Funzioni condivise per generare i pezzi. Le quote sono in mm, le mesh in metri."""
import json
import math
from pathlib import Path

import bpy  # prima di bmesh: e' bpy che lo rende disponibile
import bmesh
import numpy as np
from mathutils import Matrix, Vector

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


def curva(punti, passi=6):
    """Contorno chiuso da [(x, y, spigolo?)]: Catmull-Rom tra i punti, interrotta sugli spigoli."""
    p = [(q[0], q[1], len(q) > 2 and bool(q[2])) for q in punti]
    n, out = len(p), []
    for i in range(n):
        a, b = p[i], p[(i + 1) % n]
        prima = a if a[2] else p[i - 1]
        dopo = b if b[2] else p[(i + 2) % n]
        dritto = a[2] and b[2]
        for k in range(1 if dritto else passi):
            t = k / passi
            out.append(tuple(0.5 * (2 * a[c] + (b[c] - prima[c]) * t
                                    + (2 * prima[c] - 5 * a[c] + 4 * b[c] - dopo[c]) * t * t
                                    + (3 * a[c] - prima[c] - 3 * b[c] + dopo[c]) * t ** 3) for c in (0, 1)))
    return out


def specchia(meta):
    """Contorno intero dalla meta' destra (x >= 0), ordinata dall'alto in basso."""
    return [list(q) for q in meta] + [[-q[0], *q[1:]] for q in reversed(meta) if q[0] > 0]


def rientra(contorno, d):
    """Sposta il contorno verso l'interno di d mm lungo le normali."""
    n = len(contorno)
    area = sum(contorno[i - 1][0] * contorno[i][1] - contorno[i][0] * contorno[i - 1][1] for i in range(n))
    verso = 1 if area > 0 else -1
    out = []
    for i, (x, y) in enumerate(contorno):
        def normale(a, b):
            lx, ly = b[0] - a[0], b[1] - a[1]
            m = math.hypot(lx, ly)
            return -ly / m * verso, lx / m * verso
        n1, n2 = normale(contorno[i - 1], (x, y)), normale((x, y), contorno[(i + 1) % n])
        k = d / max(0.3, 1 + n1[0] * n2[0] + n1[1] * n2[1])
        out.append((x + (n1[0] + n2[0]) * k, y + (n1[1] + n2[1]) * k))
    return out


def estruso(nome, contorno, z0, z1, smusso=0.0, uv_mm=20):
    """Lastra dal contorno [(x, y)] in mm, con spigoli smussati. UV: un'unita' ogni uv_mm."""
    livelli = [(contorno, z0), (contorno, z1)]
    if smusso:
        dentro = rientra(contorno, smusso)
        livelli = [(dentro, z0), (contorno, z0 + smusso), (contorno, z1 - smusso), (dentro, z1)]
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    giri = [[bm.verts.new((x * MM, y * MM, z * MM)) for x, y in c] for c, z in livelli]
    n = len(contorno)
    bm.faces.new(giri[0])
    bm.faces.new(giri[-1])
    for a, b in zip(giri, giri[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    k = 1 / (uv_mm * MM)
    for f in bm.faces:
        piano = abs(f.normal.z) > 0.5
        for loop in f.loops:
            x, y, z = loop.vert.co
            loop[uv].uv = (x * k, y * k) if piano else ((x + y) * k, z * k)
    mesh = bpy.data.meshes.new(nome)
    bm.to_mesh(mesh)
    bm.free()
    ogg = bpy.data.objects.new(nome, mesh)
    bpy.context.scene.collection.objects.link(ogg)
    return ogg


def filo(nome, punti, raggio, segmenti=16):
    """Tondino lungo una linea piana [(x, y)] in mm, chiuso alle estremita'."""
    bm = bmesh.new()
    n, giri = len(punti), []
    for i, (x, y) in enumerate(punti):
        a, b = punti[max(i - 1, 0)], punti[min(i + 1, n - 1)]
        m = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, ny = -(b[1] - a[1]) / m, (b[0] - a[0]) / m
        giri.append([bm.verts.new(((x + nx * raggio * math.cos(t)) * MM, (y + ny * raggio * math.cos(t)) * MM, raggio * math.sin(t) * MM))
                     for t in (2 * math.pi * k / segmenti for k in range(segmenti))])
    bm.faces.new(giri[0])
    bm.faces.new(giri[-1])
    for a, b in zip(giri, giri[1:]):
        for k in range(segmenti):
            bm.faces.new((a[k], a[(k + 1) % segmenti], b[(k + 1) % segmenti], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(nome)
    bm.to_mesh(mesh)
    bm.free()
    ogg = bpy.data.objects.new(nome, mesh)
    bpy.context.scene.collection.objects.link(ogg)
    return ogg


def maschio(raggio, passo, z0, z1, segmenti=48):
    """Utensile per un foro filettato passante: gole chiuse, a occhio uguali a un'elica.

    raggio = nocciolo; le gole arrivano a raggio + 0,54 passi. Le gole cadono a z0 + 1,5 passi + k passi: vanno
    messe in fase con le creste della vite, altrimenti i due filetti si compenetrano.
    """
    p, z = [(0, z0), (raggio, z0)], z0 + passo
    while z < z1 - passo:
        p += [(raggio, z), (raggio + 0.54 * passo, z + passo / 2)]
        z += passo
    return tornito("maschio", p + [(raggio, z), (raggio, z1), (0, z1)], segmenti)


def lamiera(punti, spessore):
    """Contorno chiuso (r, z) di una lamiera: linea data + la stessa spostata a sinistra del verso di percorrenza."""
    n, sopra = len(punti), []
    for i, (x, y) in enumerate(punti):
        ns = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if 0 <= a and b < n:
                dx, dy = punti[b][0] - punti[a][0], punti[b][1] - punti[a][1]
                m = math.hypot(dx, dy)
                ns.append((-dy / m, dx / m))
        nx, ny = sum(v[0] for v in ns), sum(v[1] for v in ns)
        k = spessore * len(ns) / (nx * nx + ny * ny)
        sopra.append((x + nx * k, y + ny * k))
    return list(punti) + sopra[::-1]


def rettangolo(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def unisci(oggetti, nome):
    """Un solo oggetto; ogni solido resta chiuso e conserva il suo materiale."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in oggetti:
        o.select_set(True)
    bpy.context.view_layer.objects.active = oggetti[0]
    bpy.ops.object.join()
    oggetti[0].name = nome
    return oggetti[0]


def fondi(ogg, altro):
    sottrai(ogg, altro, "UNION")


def interseca(ogg, altro):
    sottrai(ogg, altro, "INTERSECT")


def cilindro(p0, p1, raggio, segmenti=48, smusso=0.5):
    """Cilindro smussato tra due punti in mm, comunque orientato."""
    a, b = Vector(p0), Vector(p1)
    n = (b - a).length
    o = tornito("cilindro", [(0, 0), (raggio - smusso, 0), (raggio, smusso), (raggio, n - smusso), (raggio - smusso, n), (0, n)], segmenti)
    return posa(o, a, (b - a).to_track_quat("Z", "Y"))


def posa(ogg, posizione_mm, rotazione=None):
    """Sposta e ruota applicando subito la trasformazione alla mesh."""
    m = Matrix.Translation(Vector(posizione_mm) * MM)
    if rotazione is not None:
        m = m @ rotazione.to_matrix().to_4x4()
    ogg.data.transform(m)
    return ogg


def come_fusione(ogg, voxel_mm=0.9, giri=8, triangoli=9000):
    """Raccorda gli spigoli come in un getto di ghisa. Le lavorazioni precise vanno fatte dopo."""
    bpy.context.view_layer.objects.active = ogg
    ogg.data.remesh_voxel_size = voxel_mm * MM
    bpy.ops.object.voxel_remesh()
    m = ogg.modifiers.new("liscia", "SMOOTH")
    m.factor, m.iterations = 0.5, giri
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = ogg.modifiers.new("riduci", "DECIMATE")
    m.ratio = min(1.0, triangoli / (2 * len(ogg.data.polygons)))
    bpy.ops.object.modifier_apply(modifier=m.name)


def uv_cubica(ogg, uv_mm=20):
    """UV proiettate sulla faccia dominante: grana uniforme su forme qualsiasi."""
    bm = bmesh.new()
    bm.from_mesh(ogg.data)
    uv = bm.loops.layers.uv.verify()
    k = 1 / (uv_mm * MM)
    for f in bm.faces:
        n = [abs(c) for c in f.normal]
        a = n.index(max(n))
        i, j = [c for c in range(3) if c != a]
        for loop in f.loops:
            loop[uv].uv = (loop.vert.co[i] * k, loop.vert.co[j] * k)
    bm.to_mesh(ogg.data)
    bm.free()


def _volume(ogg):
    bm = bmesh.new()
    bm.from_mesh(ogg.data)
    v, chiuso = bm.calc_volume(signed=True), all(e.is_manifold for e in bm.edges)
    bm.free()
    return v, chiuso


def sottrai(ogg, utensile, operazione="DIFFERENCE"):
    """Booleana. Il risolutore EXACT ogni tanto restituisce un solido sbagliato: se il volume non torna, o due solidi chiusi ne danno uno aperto, si rifa' con MANIFOLD."""
    prima, (v0, c0), (vu, cu) = ogg.data.copy(), _volume(ogg), _volume(utensile)
    minimo, massimo = {"DIFFERENCE": (v0 - vu, v0), "UNION": (max(v0, vu), v0 + vu), "INTERSECT": (0, min(v0, vu))}[operazione]
    margine = 1e-3 * max(v0, vu) + 1e-10
    for solutore in ("EXACT", "MANIFOLD"):
        if solutore == "MANIFOLD" and utensile.data.materials and ogg.data.materials:  # non sa trasferire i materiali: si accodano prima
            n = len(ogg.data.materials)
            for m in utensile.data.materials:
                ogg.data.materials.append(m)
            indici = [p.material_index + n for p in utensile.data.polygons]
            for m in list(ogg.data.materials)[:n]:
                utensile.data.materials.append(m)
            while len(utensile.data.materials) < len(ogg.data.materials):
                utensile.data.materials.append(None)
            utensile.data.polygons.foreach_set("material_index", indici)
        mod = ogg.modifiers.new("foro", "BOOLEAN")
        mod.operation, mod.solver, mod.object = operazione, solutore, utensile
        if solutore == "EXACT" and utensile.data.materials and ogg.data.materials:
            mod.material_mode = "TRANSFER"  # la superficie tagliata prende il materiale dell'utensile
        bpy.context.view_layer.objects.active = ogg
        bpy.ops.object.modifier_apply(modifier=mod.name)
        ogg.modifiers.clear()  # se il risolutore rifiuta gli ingressi il modificatore resta appeso
        v, chiuso = _volume(ogg)
        if minimo - margine <= v <= massimo + margine and (chiuso or not (c0 and cu)):
            break
        if solutore == "EXACT":
            esatto, ogg.data = ogg.data, prima.copy()
        elif not len(ogg.data.polygons):
            ogg.data = esatto  # MANIFOLD rifiuta gli ingressi aperti: meglio il primo risultato, decidera' chiudi()
    bpy.data.objects.remove(utensile, do_unlink=True)
    bm = bmesh.new()
    bm.from_mesh(ogg.data)
    era_chiuso = all(e.is_manifold for e in bm.edges)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    if not era_chiuso or all(e.is_manifold for e in bm.edges):
        bm.to_mesh(ogg.data)  # la saldatura non deve aprire un solido chiuso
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


def grana(nome, base, variazione, seme, lato=256):
    """Texture ripetibile di granelli chiari e scuri, per materiali d'attrito e simili."""
    rng = np.random.default_rng(seme)
    g = rng.normal(0, 1, (lato, lato))
    g = (g + np.roll(g, 1, 0) + np.roll(g, 1, 1) + np.roll(g, (1, 1), (0, 1))) / 2
    v = 1 + variazione * g + (rng.random((lato, lato)) > 0.985) * 1.6
    px = np.ones((lato, lato, 4), np.float32)
    px[..., :3] = np.clip(np.array(base) * v[..., None], 0, 1)
    img = bpy.data.images.new(nome, lato, lato)
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def normale_grana(nome, forza, seme, lato=256):
    """Normal map ripetibile con la buccia ruvida della fusione in sabbia."""
    rng = np.random.default_rng(seme)
    f = np.fft.fft2(rng.normal(0, 1, (lato, lato)))
    k = np.hypot(np.fft.fftfreq(lato)[:, None], np.fft.fftfreq(lato)[None, :]) * lato
    h = np.real(np.fft.ifft2(f * np.exp(-((k - 22) / 16) ** 2)))
    h /= h.std()
    dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * forza, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * forza
    m = np.sqrt(dx ** 2 + dy ** 2 + 1)
    px = np.ones((lato, lato, 4), np.float32)
    px[..., 0], px[..., 1], px[..., 2] = -dx / m / 2 + 0.5, -dy / m / 2 + 0.5, 1 / m / 2 + 0.5
    img = bpy.data.images.new(nome, lato, lato)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def ruggine(nome, metallo, macchia, quota, seme, lato=256):
    """Texture ripetibile di metallo con macchie di ruggine; quota = parte coperta (0-1)."""
    rng = np.random.default_rng(seme)
    k = np.hypot(np.fft.fftfreq(lato)[:, None], np.fft.fftfreq(lato)[None, :]) * lato
    h = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(0, 1, (lato, lato))) / (1 + (k / 14) ** 2)))
    m = np.clip((h - np.quantile(h, 1 - quota)) / h.std() * 2, 0, 1)[..., None]
    v = 1 + 0.15 * rng.normal(0, 1, (lato, lato, 1))
    px = np.ones((lato, lato, 4), np.float32)
    px[..., :3] = np.clip(np.array(metallo) * (1 - m) + np.array(macchia) * v * m, 0, 1)
    img = bpy.data.images.new(nome, lato, lato)
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def crepe(nome, seme, gomma=(0.13, 0.125, 0.115), quante=60, lato=512):
    """Texture ripetibile di gomma vecchia: crepe corte e trasversali (u = giro del tubo). Restituisce colore e normali."""
    rng = np.random.default_rng(seme)
    h = np.zeros((lato, lato))
    for _ in range(quante):
        v, u, n = rng.integers(lato), rng.integers(lato), rng.integers(lato // 12, lato // 3)
        riga = v + np.cumsum(rng.normal(0, 0.35, n))
        largo = 1.5 + 4 * np.sin(np.linspace(0, np.pi, n))
        for d in range(-6, 7):
            i, j = np.round(riga + d).astype(int) % lato, (u + np.arange(n)) % lato
            h[i, j] = np.maximum(h[i, j], np.clip(largo - abs(d), 0, 1))
    px = np.ones((lato, lato, 4), np.float32)
    px[..., :3] = np.array(gomma) * (1 + 0.12 * rng.normal(0, 1, (lato, lato, 1))) * (1 - 0.9 * h[..., None])
    col = bpy.data.images.new(nome, lato, lato)
    col.pixels.foreach_set(np.clip(px, 0, 1).ravel())
    col.pack()
    dx, dy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0)
    m = np.sqrt(dx ** 2 + dy ** 2 + 1)
    px[..., 0], px[..., 1], px[..., 2] = dx / m / 2 + 0.5, dy / m / 2 + 0.5, 1 / m / 2 + 0.5
    nor = bpy.data.images.new(nome + "_n", lato, lato)
    nor.colorspace_settings.name = "Non-Color"
    nor.pixels.foreach_set(px.ravel())
    nor.pack()
    return col, nor


def materiale(nome, colore, metallo, ruvidita, normale=None, immagine=None):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*colore, 1)
    p.inputs["Metallic"].default_value = metallo
    p.inputs["Roughness"].default_value = ruvidita
    if immagine:
        tex = m.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = immagine
        m.node_tree.links.new(tex.outputs["Color"], p.inputs["Base Color"])
    if normale:
        tex = m.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = normale
        nm = m.node_tree.nodes.new("ShaderNodeNormalMap")
        m.node_tree.links.new(tex.outputs["Color"], nm.inputs["Color"])
        m.node_tree.links.new(nm.outputs["Normal"], p.inputs["Normal"])
    return m


def vesti(ogg, mat):
    """Un solo materiale su tutto il pezzo. Le booleane lasciano slot vuoti: si azzerano prima."""
    ogg.data.materials.clear()
    ogg.data.materials.append(mat)
    ogg.data.polygons.foreach_set("material_index", [0] * len(ogg.data.polygons))


def accorpa(ogg):
    """Un posto solo per ogni materiale: MANIFOLD accoda doppioni, e l'esportatore ne farebbe superfici separate."""
    posti = list(ogg.data.materials)
    usati, unici = [posti[min(p.material_index, len(posti) - 1)] or posti[0] for p in ogg.data.polygons], []
    for m in usati:
        if m not in unici:
            unici.append(m)
    ogg.data.materials.clear()
    for m in unici:
        ogg.data.materials.append(m)
    ogg.data.polygons.foreach_set("material_index", [unici.index(m) for m in usati])


def chiudi(ogg):
    """Triangola senza creare spigoli doppi. Se il solido non resta chiuso ferma la generazione.

    Dopo molte booleane restano facce sottilissime: triangolate dall'esportatore possono condividere una diagonale.
    """
    for tolleranza in (1e-7, 1e-6, 3e-6, 1e-5, 2e-5):
        for metodo in ("BEAUTY", "EAR_CLIP"):
            bm = bmesh.new()
            bm.from_mesh(ogg.data)
            bmesh.ops.dissolve_degenerate(bm, dist=tolleranza, edges=bm.edges)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=tolleranza)
            bmesh.ops.triangulate(bm, faces=bm.faces, ngon_method=metodo)
            buono = all(e.is_manifold for e in bm.edges) and all(v.is_manifold for v in bm.verts)
            if buono:
                bm.to_mesh(ogg.data)
            bm.free()
            if buono:
                return
    raise RuntimeError(f"{ogg.name}: il solido non e' chiuso, controllare gli utensili con facce sullo stesso piano")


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
