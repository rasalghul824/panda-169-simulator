"""Bulloni, dadi e snodi fatti con lo stesso metodo: filetti con creste e gole in fase tra maschio e femmina."""
import math

from comune import arco, carica, chiudi, esporta, estruso, fondi, maschio, materiale, rifinisci, scena_vuota, sottrai, tornito, vesti

FASE = 0.825  # prima cresta sopra la punta di ogni bullone
ZINCO = ((0.70, 0.66, 0.52), 1.0, 0.32)


def quote(id_parte):
    return {k: v["valore"] for k, v in carica(id_parte)["quote"].items()}


def esagono(chiave, z0, z1):
    e = chiave / math.sqrt(3)
    return tornito("esagono", [(0, z0), (e - 1, z0), (e, z0 + 0.7), (e, z1 - 0.7), (e - 1, z1), (0, z1)], 6)


def stella(diametro, z0, z1, smusso=0.0):
    """Testa a stella di fuori (Torx esterno): sei lobi tondi, diametro da punta a punta."""
    p = [(diametro / 2 * (0.86 + 0.14 * math.cos(math.radians(6 * a))) * f(math.radians(a))) for a in range(0, 360, 5) for f in (math.cos, math.sin)]
    return estruso("stella", list(zip(p[::2], p[1::2])), z0, z1, smusso)


def filetto(raggio, passo, z0, z1, cresta):
    """Punti (r, z) di un filetto maschio tra z0 e z1, con le creste alle quote cresta + k * passo."""
    z = cresta + passo * math.ceil((z0 + passo / 2 - cresta) / passo)
    p = []
    while z <= z1 - passo / 2:
        p += [(raggio - 0.62 * passo, z - passo / 2), (raggio - 0.1, z)]
        z += passo
    return p + [(raggio - 0.62 * passo, z - passo / 2)]


def femmina(raggio, passo, z0, z1, cresta, segmenti=48):
    """Utensile per un foro filettato tra z0 e z1 (o poco oltre), con le gole sulle creste del maschio."""
    inizio = cresta - 1.5 * passo
    inizio += passo * math.floor((z0 - inizio) / passo)
    return maschio(raggio - 0.62 * passo + 0.03, passo, inizio, z1, segmenti)


def gambo(raggio, passo, lungo):
    """Punti (r, z) di un gambo filettato, dalla punta (-lungo) alla faccia d'appoggio (0). Il foro si apre con `motore.foro` e gli stessi numeri."""
    stretto = raggio - 0.62 * passo
    f = filetto(raggio, passo, -lungo + FASE - passo / 2, -0.8, -lungo + FASE)
    return [(stretto - 0.3, -lungo), *f[1:], (stretto, 0.05)]


def bullone(nome, q, liscio, colore=ZINCO):
    """z=0 = sotto la testa, gambo verso -Z. Le creste stanno a -lunghezza + FASE + k * passo."""
    r, p, n, h, rf = q["diametro_filetto"] / 2, q["passo_filetto"], q["lunghezza"], q["altezza_testa"], q["diametro_flangia"] / 2
    profilo = [(0, -n), (r - 1.1, -n), *filetto(r, p, -n + FASE - p / 2, -liscio, -n + FASE)]
    profilo += [(r - 0.05, profilo[-1][1] + 0.6), (r - 0.05, 0), (rf - 0.4, 0), (rf, 0.4), (rf, 1.4), (0.85 * rf, 2.2), (0, 2.2)]
    ogg = tornito(nome, profilo, 48)
    fondi(ogg, esagono(q["chiave"], 1.2, h))
    return finisci(ogg, colore)


def dado(nome, q, presa, lunghezza_bullone, colore=ZINCO):
    """z=0 = faccia d'appoggio, dado verso -Z. presa = distanza tra sotto-testa del bullone e faccia del dado."""
    r, p, h = q["diametro_filetto"] / 2, q["passo_filetto"], q["altezza"]
    ogg = esagono(q["chiave"], -h, 0)
    sottrai(ogg, femmina(r, p, -h - 3, 3, presa - lunghezza_bullone + FASE))
    for z, v in ((0, 1), (-h, -1)):
        sottrai(ogg, tornito("invito", [(0, z - 1.2 * v), (r - 0.9, z - 1.2 * v), (r + 1.3, z + 1 * v), (0, z + 1 * v)], 48))
    return finisci(ogg, colore)


def finisci(ogg, colore, nome="zinco"):
    vesti(ogg, materiale(nome, *colore))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


def sfera(raggio, fino, passi=12, cz=0.0):
    """Profilo di una testa sferica: dal polo (r esattamente 0) all'angolo `fino`, in gradi."""
    return [(0, cz - raggio)] + arco(0, cz, raggio, -90, fino, passi)[1:]


def fascia(area, asse, a0, a1, smusso=0.0):
    """Lastra con sagoma shapely. asse x: sagoma nel piano (y, z); asse y: nel piano (x, z)."""
    from mathutils import Matrix
    ogg = estruso("lastra", list(area.simplify(0.05).exterior.coords)[:-1], *((a0, a1) if asse == "x" else (-a1, -a0)), smusso)
    ogg.data.transform((Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))) if asse == "x" else Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))).to_4x4())
    return ogg


def tubo3d(nome, punti, raggio, lati=12):
    """Tondino lungo una spezzata nello spazio [(x, y, z)] in mm, senza torsione, chiuso ai capi."""
    import bmesh
    import bpy
    from mathutils import Vector
    p = [Vector(q) for q in punti]
    n, x, giri, bm = len(p), None, [], bmesh.new()
    for i in range(n):
        t = (p[min(i + 1, n - 1)] - p[max(i - 1, 0)]).normalized()
        x = t.orthogonal().normalized() if x is None else (x - t * x.dot(t)).normalized()
        y = t.cross(x)
        giri.append([bm.verts.new((p[i] + (x * math.cos(a) + y * math.sin(a)) * raggio) * 0.001) for a in (2 * math.pi * k / lati for k in range(lati))])
    bm.faces.new(giri[0])
    bm.faces.new(giri[-1])
    for a, b in zip(giri, giri[1:]):
        for k in range(lati):
            bm.faces.new((a[k], a[(k + 1) % lati], b[(k + 1) % lati], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(nome)
    bm.to_mesh(mesh)
    bm.free()
    ogg = bpy.data.objects.new(nome, mesh)
    bpy.context.scene.collection.objects.link(ogg)
    return ogg


def molla_tirata(nome, lunghezza, esterno, filo, spire, gancio):
    """Molla di trazione lungo Y, centrata, con l'asse in z=0. I capi piegano verso -Z di `gancio` mm, dentro i fori."""
    r, passo = (esterno - filo) / 2, filo * 1.06
    mezza, corpo = lunghezza / 2, spire * passo / 2
    capo = [(0, mezza, -gancio), (0, mezza, -1.6), (0, mezza - 0.5, -0.5), (0, mezza - 1.6, 0), (0, corpo + 3.5, 0), (r * 0.4, corpo + 1.6, 0)]
    n = int(spire * 16)
    elica = [(r * math.cos(2 * math.pi * i / 16), corpo - 2 * corpo * i / n, r * math.sin(2 * math.pi * i / 16)) for i in range(n + 1)]
    fine = [(r * 0.4, -corpo - 1.6, 0), *[(x, -y, z) for x, y, z in reversed(capo[:-1])]]
    return tubo3d(nome, capo + elica + fine, filo / 2, 10)


def genera(id_parte, crea):
    """Esporta ogni variante e, se la scheda ha modello_sx, anche la versione sinistra."""
    for nome, v in carica(id_parte)["varianti"].items():
        scena_vuota()
        print("creato", esporta(crea(nome), f"{id_parte}_{nome}.glb"))
        if "modello_sx" in v:
            scena_vuota()
            print("creato", esporta(crea(nome, sinistra=True), f"{id_parte}_{nome}_sx.glb"))


def dado_flangia(nome, q, sporge, colore=ZINCO):
    """Dado con flangia: z=0 = faccia d'appoggio, dado verso +Z. sporge = dalla faccia alla punta della vite."""
    from mathutils import Matrix
    r, p, h, rf = q["diametro_filetto"] / 2, q["passo_filetto"], q["altezza"], q["diametro_flangia"] / 2
    ogg = tornito(nome, [(0, -4.6), (0.87 * rf, -3.4), (rf, -1.8), (rf, -0.4), (rf - 0.4, 0), (0, 0)], 48)
    fondi(ogg, esagono(q["chiave"], -h, -1.2))
    sottrai(ogg, femmina(r, p, -h - 3, 3, -sporge + FASE))
    for z, v in ((0, 1), (-h, -1)):
        sottrai(ogg, tornito("invito", [(0, z - 1.2 * v), (r - 0.9, z - 1.2 * v), (r + 1.3, z + 1 * v), (0, z + 1 * v)], 48))
    ogg.data.transform(Matrix.Rotation(math.pi, 4, "X"))
    return finisci(ogg, colore)
