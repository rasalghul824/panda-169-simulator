"""Pneumatico 155/80 R13 79T gonfio, montato sul cerchio. Stessa origine del cerchio, +Z = lato esterno.

Griglia (angolo x sezione): il battistrada e' scavato spostando i vertici, cosi' il fondo delle scolpiture non
cambia con l'usura e affiorano gli indicatori da 1,6 mm.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comune import MM, bmesh, bpy, carica, esporta, materiale, np, rifinisci, scena_vuota  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

ID = "pneumatico_ant"
TASSELLI = 72
SOLCHI = (-33.0, -11.0, 11.0, 33.0)
LARGO = 6.5
BORDO = 57.0  # meta' larghezza del battistrada


def sezione(q):
    """Mezzo contorno esterno e mezzo interno (r, z), dal tallone al centro."""
    r, re, w = q["diametro_calettamento"] / 2, q["diametro_esterno"] / 2, q["larghezza_gonfio"] / 2
    fuori = [(r - 0.9, 46.5), (r + 0.25, 60.5), (r + 2.4, 62.4), (r + 6.2, 63.2), (r + 11.5, 64.2), (r + 14.6, 66.3), (r + 16, 71.5), (r + 22, 74.5), (r + 32, w - 1.5),
             (r + 46, w), (r + 62, w - 0.6), (r + 80, w - 4), (r + 98, w - 10.5), (r + 109, w - 16), (re - 8, 61), (re - 4.2, BORDO + 0.6)]
    dentro = [(r + 2.5, 46), (r + 9, 53), (r + 18, 60.5), (r + 30, 68), (r + 46, w - 7), (r + 64, w - 7.6), (r + 82, w - 12), (r + 97, 58), (r + 105, 48), (r + 109, 34), (r + 110.8, 15)]
    return fuori, dentro


def cresta(q, z):
    """Raggio del battistrada nuovo: leggermente bombato."""
    return q["diametro_esterno"] / 2 - 4.0 * (abs(z) / BORDO) ** 2.6


def consumo(variante, z):
    t = min(abs(z) / BORDO, 1)
    return {"nuovo": 0.0, "consumato": 6.5, "bordi": 2 + 4.2 * max(0, (t - 0.35) / 0.4) ** 1.5 if t < 0.75 else 6.2,
            "centro": 6.2 if t < 0.25 else 2 + 4.2 * max(0, 1 - (t - 0.25) / 0.4) ** 1.5}[variante]


def griglia(q, variante):
    """Punti della sezione e, per il battistrada, larghezza e tipo di scavo."""
    pieno = q["battistrada_nuovo"]
    zz = []  # (z, profondita' longitudinale)
    for s in SOLCHI:
        zz += [(s - LARGO / 2, 0), (s - LARGO / 2 + 0.9, 1), (s + LARGO / 2 - 0.9, 1), (s + LARGO / 2, 0)]
    zz += [(z, 0) for z in (-BORDO, -52, -45, -39, -22, 0, 22, 39, 45, 52, BORDO)]
    zz.sort()
    frazioni = [(0.0, 0), (0.05, 1), (0.22, 1), (0.27, 0), (0.64, 0)]
    angoli = [(2 * math.pi * (i + f) / TASSELLI, tacca, i) for i in range(TASSELLI) for f, tacca in frazioni]
    fuori, dentro = sezione(q)

    def raggio(z, solco, tacca, i):
        base = cresta(q, z)
        fondo = base - pieno
        if solco:
            return base - pieno + (q["battistrada_minimo"] if i % 12 == 0 else 0) if consumo(variante, z) < pieno - 1.7 or i % 12 else base - consumo(variante, z)
        su = base - consumo(variante, z)
        if tacca and 38 < abs(z) < 56:  # intagli laterali, meno profondi dei solchi
            return min(su, fondo + 1.0)
        if tacca and abs(z) < 12 and i % 2 == 0 and abs(z) < 1:
            return min(su, fondo + 2.5)
        return su

    return zz, angoli, fuori, dentro, raggio


def scritte():
    """Fianco con la sola sigla di misura: nessun marchio."""
    im = Image.new("RGB", (4096, 256), (7, 7, 7))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 78)
    for x in (420, 2468):
        d.text((x, 92), "155/80 R13  79T", font=f, fill=(38, 38, 38))
        d.text((x + 1130, 104), "TUBELESS", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 54), fill=(30, 30, 30))
    px = np.ones((256, 4096, 4), np.float32)
    px[..., :3] = np.asarray(im, np.float32)[::-1] / 255
    img = bpy.data.images.new("t_fianco", 4096, 256)
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    et = carica("cerchio_ant")["quote"]["campanatura_et"]["valore"]
    zz, angoli, fuori, dentro, raggio = griglia(q, variante)
    # Anello chiuso: battistrada da -z a +z, fianco esterno, tallone, interno, tallone, fianco interno.
    su = [("b", z, s) for z, s in zz]
    giu = [("f", r, z) for r, z in fuori[::-1]] + [("i", r, z) for r, z in dentro]
    sotto = [("i", r, -z) for r, z in dentro[::-1]] + [("f", r, -z) for r, z in fuori]
    anello = su + giu + sotto
    n, m = len(anello), len(angoli)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    righe = []
    for a, tacca, i in angoli:
        ca, sa = math.cos(a), math.sin(a)
        riga = []
        for tipo, p1, p2 in anello:
            r, z = (raggio(p1, p2, tacca, i), p1) if tipo == "b" else (p1, p2)
            riga.append(bm.verts.new((r * ca * MM, r * sa * MM, (z - et) * MM)))
        righe.append(riga)
    r0, r1 = fuori[6][0], fuori[-3][0]
    for i in range(m):
        k = (i + 1) % m
        for j in range(n):
            l = (j + 1) % n
            f = bm.faces.new((righe[i][j], righe[k][j], righe[k][l], righe[i][l]))
            fianco = anello[j][0] == "f" and anello[l][0] == "f"
            f.material_index = 1 if fianco else 0
            for loop, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, l), (i, l))):
                u = angoli[ii][0] / (2 * math.pi) if ii < m else 1.0
                t = anello[jj]
                if fianco:  # letta da fuori: sul lato -Z il verso si inverte
                    loop[uv].uv = (1 - u if t[2] > 0 else u, (t[1] - r0) / (r1 - r0))
                else:
                    loop[uv].uv = (u * 36, jj / 4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(ID)
    bm.to_mesh(mesh)
    bm.free()
    ogg = bpy.data.objects.new(ID, mesh)
    bpy.context.scene.collection.objects.link(ogg)
    ogg.data.materials.append(materiale("battistrada", (0.022, 0.022, 0.023), 0, 0.85))
    ogg.data.materials.append(materiale("fianco", (0.03, 0.03, 0.03), 0, 0.7, immagine=scritte()))
    rifinisci(ogg, 35)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
