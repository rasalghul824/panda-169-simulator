"""Attrezzi grossi e da forza: cric, cavalletti, gru, cric da cambi, estrattori, compressori, avvitatore, dime, cacciaspine, chiave per ghiera.

Li chiama blender/attrezzi.py, che presta i suoi mattoni con `usa`. Appoggiati su z 0. Forme usuali in officina, misure stimate: nessun modello in commercio.
"""
import math

from comune import MM, cilindro, estruso, posa, rettangolo, sottrai, tornito
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Euler, Matrix, Vector  # noqa: E402

import strumenti as S  # noqa: E402

m = cil = scatola = girato = None


def usa(*mattoni):
    global m, cil, scatola, girato
    m, cil, scatola, girato = mattoni


def _g(*gradi):
    return Euler([math.radians(x) for x in gradi])


def piastra(profilo, y0, y1, colore, smusso=1.0, fori=()):
    """Lamiera vista di fianco: profilo in (x, z), spessore in y. fori = (x, z, raggio)."""
    o = estruso("piastra", profilo, -y1, -y0, smusso)
    for x, z, r in fori:
        sottrai(o, cilindro((x, z, -y1 - 5), (x, z, -y0 + 5), r, 24, 0))
    return m(posa(o, (0, 0, 0), _g(90, 0, 0)), colore)


def traversa(profilo, x0, x1, colore, smusso=1.0):
    """Profilo in (y, z), lungo x."""
    return m(posa(estruso("traversa", profilo, x0, x1, smusso), (0, 0, 0), _g(90, 0, 90)), colore)


def lungo(a, b, profilo, colore, seg=40):
    """Tornito con l'asse da a verso b; profilo = (raggio, distanza da a)."""
    a, b = Vector(a), Vector(b)
    o = tornito("lungo", profilo, seg)
    return m(posa(o, tuple(a), (b - a).to_track_quat("Z", "Y").to_euler()), colore)


def filetto(a, b, r, passo=2.5, colore="acciaio"):
    """Barra filettata: creste e gole vere, senza l'elica."""
    n = (Vector(b) - Vector(a)).length
    p = [(0, 0), (r * 0.82, 0)]
    k = passo / 2
    while k < n - passo / 2:
        p += [(r, k), (r * 0.82, k + passo / 2)]
        k += passo
    return lungo(a, b, p + [(r * 0.82, n), (0, n)], colore, 18)


def dado(a, b, chiave, colore="acciaio"):
    n = (Vector(b) - Vector(a)).length
    e = chiave / math.sqrt(3)
    o = tornito("dado", [(0, 0), (e * 0.9, 0), (e, e * 0.08), (e, n - e * 0.08), (e * 0.9, n), (0, n)], 6)
    return m(posa(o, tuple(a), (Vector(b) - Vector(a)).to_track_quat("Z", "Y").to_euler()), colore, 20)


def ruota(x, y, r, largo, colore="acciaio", gomma=False):
    """Ruota con l'asse lungo y, a terra."""
    q = largo / 2
    o = [lungo((x, y - q, r), (x, y + q, r), [(0, 0), (r * 0.30, 0), (r * 0.34, 1), (r * 0.36, q * 0.5), (r * 0.72, q * 0.5), (r * 0.78, 0), (r - 2, 0), (r, 2), (r, largo - 2), (r - 2, largo), (r * 0.78, largo), (r * 0.72, q * 1.5), (r * 0.36, q * 1.5), (r * 0.34, largo - 1), (r * 0.30, largo), (0, largo)], colore, 48)]
    return o + ([cil((x, y - q - 3, r), (x, y + q + 3, r), r * 0.22, "acciaio")] if gomma else [])


def pivottante(x, y, r, z, gomma="gomma"):
    """Rotella girevole: ruota, forcella, ralla col perno. z = sotto della piastra."""
    s = r * 0.42
    out = ruota(x + r * 0.45, y, r, s * 1.5, gomma, True)
    for k in (-1, 1):
        a, b = sorted((y + k * s, y + k * (s + 3)))
        out.append(piastra([(x + r * 0.45 - r * 0.3, r * 0.75), (x + r * 0.45 + r * 0.3, r * 0.75), (x + r * 0.62, r * 1.3), (x + r * 0.5, z - 9), (x - r * 0.5, z - 9)], a, b, "acciaio", 0.6))
    return out + [scatola(x - r * 0.62, x + r * 0.62, y - s - 4, y + s + 4, z - 13, z - 8, "acciaio", 1.2), girato([(0, 0), (r * 0.58, 0), (r * 0.62, 2), (r * 0.62, 6), (r * 0.5, 9), (0, 9)], "acciaio", 40, (x, y, z - 9))]


def anello(punti, r, normale, seg=10):
    """Tondino chiuso su se stesso, su un piano con questa normale."""
    p = [Vector(x) for x in punti]
    n = Vector(normale)
    bm = bmesh.new()
    giri = []
    for i in range(len(p)):
        u = n.cross((p[(i + 1) % len(p)] - p[i - 1]).normalized())
        giri.append([bm.verts.new((p[i] + (u * math.cos(2 * math.pi * k / seg) + n * math.sin(2 * math.pi * k / seg)) * r) * MM) for k in range(seg)])
    for i in range(len(p)):
        a, b = giri[i - 1], giri[i]
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("anello")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("anello", me)
    bpy.context.collection.objects.link(o)
    return o


def catena(da, z1, n, filo=4.0, lungo_=26.0):
    """Maglie vere, una girata di 90 gradi sull'altra, da `da` in giu'."""
    out = []
    x, y, z = da
    passo = (z - z1) / n
    for k in range(n):
        c = z - passo * (k + 0.5)
        a, h = lungo_ * 0.36, max(passo / 2 + filo * 0.9, 9)
        giro = []
        for t in range(20):
            w = 2 * math.pi * t / 20
            u, v = a * math.cos(w), h * math.sin(w) if abs(math.sin(w)) > 0.98 else (h - a) * (1 if math.sin(w) >= 0 else -1) + a * math.sin(w)
            giro.append((x + (u if k % 2 else 0), y + (0 if k % 2 else u), c + v))
        out.append(m(anello(giro, filo, (0, 1, 0) if k % 2 else (1, 0, 0)), "acciaio", 60))
    return out


# --- alzare ---------------------------------------------------------------------------------------------------------

def cric():
    """Cric a carrello: due fiancate sagomate, ruotone davanti, rotelle girevoli dietro, braccio, piattello zigrinato, pompa e manico col suo snodo."""
    out = []
    fianco = [(-330, 44), (-318, 24), (-270, 20), (120, 34), (250, 62), (318, 74), (330, 96), (322, 138), (290, 150), (210, 150), (120, 122), (-60, 96), (-300, 78), (-328, 66)]
    for s in (-1, 1):
        a, b = sorted((s * 86, s * 92))
        out.append(piastra(fianco, a, b, "rosso", 1.4, [(-120, 62, 16), (-20, 72, 16), (80, 84, 16)]))
        out.append(piastra([(-300, 74), (-60, 92), (120, 118), (210, 146), (290, 146), (290, 151), (208, 151), (118, 123), (-60, 97), (-300, 79)], *sorted((s * 92, s * 106)), "rosso", 1.0))     # il bordo piegato in fuori
        out += ruota(-290, s * 66, 34, 30)
        out += pivottante(268, s * 66, 24, 74, "acciaio")
        out += [dado((205, s * 92, 108), (205, s * 104, 108), 22), dado((-290, s * 92, 34), (-290, s * 102, 34), 19)]
        # tiranti che tengono dritto il piattello
        out.append(m(S.tubo([(-246, s * 58, 108), (-120, s * 58, 102), (150, s * 58, 118)], [5, 5], 14), "acciaio"))
    out += [cil((-290, -96, 34), (-290, 96, 34), 9, "acciaio"), cil((205, -100, 108), (205, 100, 108), 13, "acciaio"), cil((60, -88, 62), (60, 88, 62), 7, "acciaio")]
    # braccio: scatola che si stringe verso il piattello
    braccio = [(-268, 80), (-262, 112), (-230, 122), (120, 138), (228, 132), (232, 92), (190, 82), (60, 88), (-200, 70)]
    for s in (-1, 1):
        out.append(piastra(braccio, *sorted((s * 40, s * 47)), "rosso", 1.2, [(-60, 100, 13), (30, 108, 13)]))
    out.append(piastra([(-232, 116), (118, 132), (196, 130), (196, 136), (118, 139), (-232, 123)], -41, 41, "rosso", 1.0))
    # piattello con le punte e il tampone di gomma
    p = tornito("piattello", [(0, 0), (22, 0), (24, 12), (50, 16), (55, 20), (55, 34), (49, 34), (47, 24), (0, 24)], 64)
    for k in range(12):
        a = math.radians(30 * k)
        sottrai(p, posa(cilindro((0, 0, 0), (0, 0, 40), 7, 16, 0), (54 * math.cos(a), 54 * math.sin(a), 29)))
    out += [m(posa(p, (-246, 0, 116)), "acciaio"), girato([(0, 0), (44, 0), (46, 2), (46, 14), (42, 17), (0, 17)], "gomma", 48, (-246, 0, 139))]
    # pompa: cilindro, serbatoio, valvola
    out += [lungo((40, 0, 66), (236, 0, 78), [(0, 0), (9, 0), (9, 40), (26, 40), (28, 43), (28, 186), (26, 190), (0, 190)], "nero"), scatola(196, 300, -44, 44, 52, 118, "nero", 7), dado((250, 0, 118), (250, 0, 126), 17, "ottone"), lungo((300, -26, 86), (322, -26, 86), [(0, 0), (8, 0), (8, 18), (6, 22), (0, 22)], "acciaio")]
    out += [lungo((286, 26, 100), (302, 26, 150), [(0, 0), (9, 0), (9, 34), (6, 36), (6, 52), (0, 52)], "acciaio")]
    # snodo del manico e manico in due pezzi con l'impugnatura
    v = Vector((330, 0, 650)).normalized()
    b = Vector((276, 0, 132))
    out += [cil((276, -50, 132), (276, 50, 132), 9, "acciaio"), *[scatola(262, 292, *sorted((s * 38, s * 46)), 112, 150, "nero", 3) for s in (-1, 1)]]
    pt = lambda k: tuple(b + v * k)
    out += [lungo(pt(-22), pt(120), [(0, 0), (26, 0), (30, 4), (30, 40), (23, 52), (23, 138), (21, 142), (0, 142)], "rosso"), lungo(pt(118), pt(760), [(0, 0), (15, 0), (15, 330), (17, 332), (17, 372), (15, 374), (15, 642), (0, 642)], "nero"),
            m(posa(cilindro((0, -34, 0), (0, 34, 0), 5, 16, 0.5), pt(84)), "acciaio"), m(S.tubo([pt(k) for k in (640, 646, 660, 700, 740, 762, 770)], [16, 19, 20.5, 19.5, 20.5, 19.5, 13], 48, 1.0, 12, 0.08), "gomma", 40)]
    # maniglia per portarlo
    return out + [m(S.tubo(S.liscia([(-40, -92, 86), (-40, -118, 92), (-10, -126, 96), (40, -126, 100), (70, -118, 104), (70, -92, 104)], 8), [5.5, 5.5], 14), "acciaio")]


def cavalletti():
    """Coppia di cavalletti a cremagliera: quattro gambe di angolare, collare, asta dentata, leva col nottolino, sella a U."""
    out = []
    for y in (-190, 190):
        for a in (-1, 1):
            for b in (-1, 1):
                su, giu = Vector((a * 26, y + b * 26, 262)), Vector((a * 122, y + b * 122, 4))
                d = (su - giu).normalized()
                n = (su - giu).length
                x = Vector((-a, 0, 0))
                w = d.cross(x).normalized()
                x = w.cross(d).normalized()
                q = 1 if w.y * -b > 0 else -1       # le ali dell'angolare guardano in dentro
                prof = [(0, 0), (34, 0), (34, 4), (4, 4), (4, 34), (0, 34)]
                prof = prof if q > 0 else [(i, -j) for i, j in reversed(prof)]
                o = estruso("angolare", prof, 0, n, 0.8)
                rot = Matrix((x, w, d)).transposed()
                out.append(m(posa(o, tuple(giu), rot.to_euler()), "rosso"))
                out.append(scatola(*sorted((a * 122 - a * 34, a * 122 + a * 10)), *sorted((y + b * 122 - b * 34, y + b * 122 + b * 10)), 0, 5, "rosso", 1.4))
        # fasce che legano le gambe
        k = 92
        out += [scatola(-k + 4, k - 4, y - k - 2, y - k + 2, 84, 110, "rosso", 0.8), scatola(-k + 4, k - 4, y + k - 2, y + k + 2, 84, 110, "rosso", 0.8), scatola(-k - 2, -k + 2, y - k + 4, y + k - 4, 84, 110, "rosso", 0.8), scatola(k - 2, k + 2, y - k + 4, y + k - 4, 84, 110, "rosso", 0.8)]
        c = estruso("collare", rettangolo(-31, 31, y - 31, y + 31), 236, 318, 3)
        sottrai(c, estruso("luce", rettangolo(-21, 21, y - 15, y + 15), 200, 340))
        out.append(m(c, "rosso"))
        # asta coi denti
        asta = [(-18, 60), (14, 60)]
        z = 70
        while z < 392:
            asta += [(14, z), (20, z + 4), (20, z + 9), (14, z + 20)]
            z += 23
        out.append(piastra(asta + [(14, 412), (-18, 412)], y - 13, y + 13, "acciaio", 0.8))
        # sella
        out.append(traversa([(y - 48, 446), (y - 48, 420), (y - 30, 408), (y + 30, 408), (y + 48, 420), (y + 48, 446), (y + 38, 446), (y + 34, 427), (y - 34, 427), (y - 38, 446)], -26, 26, "acciaio", 2.2))
        # leva del nottolino e spina di sicurezza
        out += [cil((30, y - 40, 296), (30, y + 40, 296), 6, "acciaio"), m(S.tubo(S.liscia([(30, y + 36, 296), (56, y + 38, 288), (92, y + 38, 250), (118, y + 38, 212)], 8), [6.5, 6.5, 6], 14), "acciaio"), m(S.tubo([(100, y + 38, 238), (106, y + 38, 230), (120, y + 38, 210), (128, y + 38, 198)], [8, 10, 10, 7], 20), "gomma"),
                cil((-46, y, 252), (46, y, 252), 5, "acciaio"), *catena((-44, y - 6, 250), 176, 5, 1.5, 11)]
    return out


def gru():
    """Gru pieghevole: base a V con le ruote, colonna, braccio a cannocchiale coi fori, martinetto, catena e gancio con la sicura."""
    out = []
    for s in (-1, 1):
        a = Vector((520, s * 120, 116))
        b = Vector((-600, s * 330, 116))
        d = (b - a)
        o = estruso("gamba", rettangolo(0, d.length, -30, 30), -30, 30, 5)
        out.append(m(posa(o, tuple(a), Euler((0, 0, math.atan2(d.y, d.x)))), "blu"))
        out += pivottante(-560, s * 322, 36, 86, "nero") + pivottante(470, s * 200, 36, 86, "nero")
        out += [cil((500, s * 124, 80), (500, s * 124, 156), 8, "acciaio"), dado((500, s * 124, 146), (500, s * 124, 157), 24)]
        # puntoni della colonna
        out.append(m(S.tubo([(330, s * 156, 146), (420, s * 100, 360), (500, s * 40, 640)], [13, 13], 20), "blu"))
        # piastre in testa e base della colonna
        out.append(piastra([(470, 1340), (570, 1340), (570, 1452), (548, 1478), (496, 1478), (470, 1452)], *sorted((s * 41, s * 49)), "blu", 1.5))
        out.append(piastra([(440, 86), (600, 86), (600, 150), (566, 260), (474, 260), (440, 150)], *sorted((s * 41, s * 49)), "blu", 1.5))
        out.append(piastra([(400, 640), (490, 620), (490, 740), (424, 728)], *sorted((s * 34, s * 41)), "blu", 1.5, [(432, 686, 9)]))
    out += [scatola(440, 600, -150, 150, 86, 146, "blu", 5), scatola(480, 560, -40, 40, 140, 1420, "blu", 6)]
    # braccio: due tubi quadri uno dentro l'altro, coi fori delle portate
    t = math.radians(7)
    d = Vector((-math.cos(t), 0, math.sin(t)))
    o0 = Vector((520, 0, 1430))
    pt = lambda k, su=0.0: tuple(o0 + d * k + Vector((math.sin(t), 0, math.cos(t))) * su)
    for x0, x1, q, col in ((-40, 640, 38, "blu"), (560, 1060, 29, "blu")):
        o = estruso("braccio", rettangolo(x0, x1, -q, q), -q, q, 4)
        for k in ((600,) if x0 < 0 else (700, 800, 900, 1000)):
            sottrai(o, cilindro((k, -80, 0), (k, 80, 0), 8, 24, 0))
        out.append(m(posa(o, tuple(o0), Euler((0, math.pi + t, 0))), col))
    out += [cil((pt(600)[0], -56, pt(600)[2]), (pt(600)[0], 50, pt(600)[2]), 7.5, "acciaio"), m(S.tubo(S.liscia([(pt(600)[0], -54, pt(600)[2]), (pt(600)[0], -66, pt(600)[2] - 12), (pt(600)[0], -62, pt(600)[2] - 34)], 6), [3, 3], 10), "acciaio"),
            cil((520, -56, 1430), (520, 56, 1430), 13, "acciaio"), *[dado((520, s * 49, 1430), (520, s * 62, 1430), 30) for s in (-1, 1)]]
    # martinetto
    b, c = Vector((432, 0, 686)), Vector(pt(470, -44))
    n = (c - b).length
    out += [lungo(tuple(b), tuple(c), [(0, -22), (17, -22), (17, 10), (34, 14), (36, 18), (36, n * 0.62), (33, n * 0.62 + 6), (16, n * 0.62 + 8), (16, n), (0, n)], "nero"), cil((432, -48, 686), (432, 48, 686), 8.5, "acciaio"),
            *[piastra([(c.x - 30, c.z + 14), (c.x + 30, c.z + 18), (c.x + 16, c.z - 18), (c.x - 16, c.z - 18)], *sorted((s * 20, s * 27)), "blu", 1.2) for s in (-1, 1)], cil((c.x, -34, c.z - 2), (c.x, 34, c.z - 2), 8, "acciaio")]
    e = (c - b).normalized()
    pompa = b + e * 40
    out += [cil(tuple(pompa + Vector((0, -34, 0))), tuple(pompa + Vector((0, -62, 0))), 13, "nero"), m(S.tubo([(pompa.x, -60, pompa.z), (pompa.x + 60, -62, pompa.z + 60), (pompa.x + 270, -64, pompa.z + 250)], [9, 9], 18), "acciaio"),
            m(S.tubo([(pompa.x + 180, -63, pompa.z + 168), (pompa.x + 186, -63, pompa.z + 174), (pompa.x + 230, -64, pompa.z + 214), (pompa.x + 276, -64, pompa.z + 256), (pompa.x + 282, -64, pompa.z + 262)], [10, 13, 14, 13, 8], 32, 1, 10, 0.08), "gomma", 40)]
    # maniglione per spingerla
    out.append(m(S.tubo(S.liscia([(556, -36, 900), (640, -60, 910), (672, -120, 920), (676, 0, 924), (672, 120, 920), (640, 60, 910), (556, 36, 900)], 9), [11, 11], 18), "acciaio"))
    # catena e gancio
    g = pt(1030, -30)
    out += catena((g[0], 0, g[2] + 6), g[2] - 190, 7, 6, 40)
    z = g[2] - 205
    out += [lungo((g[0], 0, z + 22), (g[0], 0, z - 22), [(0, 0), (12, 0), (15, 4), (15, 34), (11, 44), (0, 44)], "acciaio", 32),
            m(S.tubo(S.liscia([(g[0], 0, z - 16), (g[0] + 4, 0, z - 34), (g[0] + 30, 0, z - 58), (g[0] + 32, 0, z - 88), (g[0], 0, z - 112), (g[0] - 32, 0, z - 92), (g[0] - 40, 0, z - 62)], 8), [11, 12, 14, 17, 18, 14, 6], 28, 1.25, normale=(0, 1, 0)), "acciaio", 50), m(S.tubo([(g[0] + 14, 0, z - 40), (g[0] - 32, 0, z - 66)], [4, 4], 12), "acciaio")]
    return out


def cric_cambio():
    """Cric da cambi: base a croce con rotelle, corpo idraulico col pedale, stelo, testa inclinabile con le staffe registrabili e la catena."""
    out = []
    for k in range(4):
        a = math.radians(45 + 90 * k)
        o = estruso("razza", [(30, -26), (250, -20), (278, -20), (278, 20), (250, 20), (30, 26)], 62, 92, 4)
        out.append(m(posa(o, (0, 0, 0), Euler((0, 0, a))), "blu"))
        out += pivottante(258 * math.cos(a), 258 * math.sin(a), 24, 62, "nero")
        f = estruso("fazzoletto", [(34, 0), (150, 0), (34, 90)], -4, 4, 1)
        out.append(m(posa(f, (0, 0, 91), Euler((math.pi / 2, 0, a))), "blu"))
    out += [girato([(0, 0), (52, 0), (56, 4), (56, 30), (44, 38), (40, 44), (40, 350), (43, 353), (43, 376), (36, 384), (0, 384)], "blu", 56, (0, 0, 60)), girato([(0, 0), (30, 0), (32, 3), (32, 13), (24, 16), (19, 16), (19, 214), (0, 214)], "acciaio", 48, (0, 0, 442))]
    # pompa e pedale
    out += [cil((44, 0, 110), (44, 0, 214), 17, "nero"), cil((44, 0, 210), (44, 0, 244), 8, "acciaio"), m(S.tubo(S.liscia([(20, 34, 236), (60, 30, 240), (130, 10, 214), (196, 0, 172)], 8), [8, 8], 16), "acciaio"), scatola(178, 226, -34, 34, 160, 172, "gomma", 3), dado((-44, 0, 150), (-66, 0, 150), 17, "acciaio"), cil((-60, -26, 150), (-60, 26, 150), 4, "acciaio")]
    # testa: snodo, volantino dell'inclinazione, piatto traforato
    out += [scatola(-34, 34, -30, 30, 652, 672, "blu", 3), *[piastra([(-26, 668), (26, 668), (18, 712), (-18, 712)], *sorted((s * 22, s * 30)), "blu", 1.2) for s in (-1, 1)], cil((0, -38, 696), (0, 38, 696), 7, "acciaio"), filetto((30, 0, 676), (128, 0, 700), 7, 3), lungo((124, 0, 699), (138, 0, 702), [(0, 0), (20, 0), (22, 2), (22, 12), (20, 14), (0, 14)], "nero")]
    piatto = estruso("piatto", S.stondato(-180, 180, -140, 140, 18), 710, 718, 1.5)
    for x in (-110, 0, 110):
        for s in (-1, 1):
            sottrai(piatto, estruso("asola", S.stondato(x - 36, x + 36, s * 88 - 7, s * 88 + 7, 6.5), 700, 730))
    sottrai(piatto, estruso("luce", S.stondato(-110, 110, -44, 44, 16), 700, 730))
    out.append(m(piatto, "acciaio"))
    for x in (-150, 150):
        for s in (-1, 1):
            q = 1 if x > 0 else -1
            out.append(piastra([(x - q * 44, 718), (x + q * 22, 718), (x + q * 30, 764), (x + q * 22, 766), (x + q * 13, 726), (x - q * 44, 726)] if q > 0 else [(x - q * 44, 726), (x + q * 13, 726), (x + q * 22, 766), (x + q * 30, 764), (x + q * 22, 718), (x - q * 44, 718)], s * 88 - 19, s * 88 + 19, "acciaio", 1.0))
            out += [dado((x - q * 28, s * 88, 726), (x - q * 28, s * 88, 734), 17), scatola(*sorted((x + q * 12, x + q * 22)), s * 88 - 17, s * 88 + 17, 728, 760, "gomma", 2)]
    # catena di sicurezza raccolta sul bordo
    return out + catena((-176, 138, 716), 560, 9, 3.2, 20)


# --- forza ----------------------------------------------------------------------------------------------------------

def avvitatore(quadro):
    """Avvitatore a impulsi ad aria: martelletti nel naso di alluminio, motore, impugnatura inclinata col grilletto, selettore e attacco rapido. z = asse, dal quadro in su."""
    v = Vector((math.cos(math.radians(10)), 0, -math.sin(math.radians(10))))
    b = Vector((18, 0, 140))
    pt = lambda k, su=0.0: tuple(b + v * k + Vector((0, 0, su)))
    corpo = tornito("corpo", [(0, 62), (31, 62), (33, 65), (33, 122), (32, 128), (32, 168), (30, 172), (0, 172)], 64)
    out = [quadro, girato([(0, 0), (12, 0), (14, 1.5), (14, 9), (17, 14), (22, 22), (29, 34), (32, 46), (32.5, 60), (31, 64), (0, 64)], "acciaio", 64), m(corpo, "nero")]
    for a in range(0, 360, 45):      # nervature sul corpo
        t = math.radians(a + 22.5)
        out.append(m(posa(estruso("nervo", S.stondato(-2, 2.4, -3, 3, 1.5, 3), 72, 120, 1), (32.4 * math.cos(t), 32.4 * math.sin(t), 0), Euler((0, 0, t))), "nero"))
    out += [girato([(0, 170), (33, 170), (35, 173), (35, 186), (32, 194), (24, 199), (0, 199)], "rosso", 64), *[dado((25 * math.cos(math.radians(a)), 25 * math.sin(math.radians(a)), 190), (25 * math.cos(math.radians(a)), 25 * math.sin(math.radians(a)), 201), 6) for a in (45, 135, 225, 315)],
            girato([(0, 0), (13, 0), (14, 1), (14, 7), (12, 9), (0, 9)], "nero", 6, (0, 0, 198)), scatola(-2, 2, 0, 12, 206, 209, "bianco", 0.4)]
    # impugnatura: sagoma piena con incavo per le dita, gomma sul dorso
    guida = [pt(k) for k in (0, 14, 34, 60, 90, 120, 142, 150)]
    out += [m(S.tubo(guida, [20, 22, 21, 19.5, 20.5, 20, 22, 21], 48, 1.25), "nero", 45), m(S.tubo([pt(k, 3.5) for k in (40, 48, 60, 90, 116, 124)], [16, 19.2, 19.6, 20.6, 20.0, 16], 48, 1.22, 14, 0.05), "gomma", 45)]
    g = pt(36, -20)
    out += [m(posa(estruso("grilletto", S.stondato(-11, 11, -7, 7, 4), 0, 17, 2), (g[0], 0, g[2] - 14), Euler((0, math.radians(10), 0))), "rosso"), m(posa(cilindro((0, -21, 0), (0, 21, 0), 4.5, 24, 0.8), pt(20, 4)), "acciaio")]
    # base: scarico dell'aria forato e innesto rapido
    out += [lungo(pt(148), pt(160), [(0, 0), (25, 0), (26, 2), (26, 10), (24, 12), (0, 12)], "acciaio", 48), *[m(posa(cilindro((0, 0, 0), (0, 0, 1.2), 1.7, 12, 0), tuple(Vector(pt(159.6)) + Vector((0, 16 * math.cos(a), 0)) + v.cross(Vector((0, 1, 0))) * 16 * math.sin(a)), v.to_track_quat("Z", "Y").to_euler()), "nero") for a in (2 * math.pi * k / 10 for k in range(10))],
            dado(pt(160), pt(170), 17, "ottone"), lungo(pt(170), pt(196), [(0, 0), (6, 0), (6, 5), (4.2, 7), (4.2, 12), (6, 14), (6, 18), (4.4, 26), (0, 26)], "acciaio", 32)]
    return out


def estrattore():
    """Tre griffe forgiate su una crociera, vite centrale filettata con la punta conica e l'esagono."""
    z = 62
    out = [filetto((-46, 0, z), (112, 0, z), 9, 2.4), lungo((-46, 0, z), (-62, 0, z), [(0, 0), (8, 0), (8, 6), (1.2, 16), (0, 16)], "acciaio", 32), dado((112, 0, z), (134, 0, z), 19), cil((134, 0, z), (138, 0, z), 6, "acciaio")]
    c = tornito("crociera", [(9.4, 0), (18, 0), (20, 2), (20, 26), (18, 28), (9.4, 28)], 48)
    out.append(m(posa(c, (34, 0, z), _g(0, 90, 0)), "nero"))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        giro = Euler((a, 0, 0))
        def met(o, col, ang=35):
            return m(posa(o, (0, 0, z), giro), col, ang)
        for s in (-1, 1):          # orecchie doppie della crociera
            o = posa(estruso("orecchia", [(38, 14), (58, 14), (56, 44), (52, 49), (44, 49), (40, 44)], -s * 7 - 2.5, -s * 7 + 2.5, 1), (0, 0, 0), _g(90, 0, 0))
            out.append(met(o, "nero"))
        # griffa: fusto rastremato e unghia
        g = [(56, 34), (60, 42), (56, 50), (40, 52), (-20, 57), (-58, 58), (-74, 54), (-78, 40), (-75, 34), (-68, 34), (-66, 43), (-58, 47), (-20, 46), (36, 38), (44, 33)]
        o = posa(estruso("griffa", g, -4.4, 4.4, 1.4), (0, 0, 0), _g(90, 0, 0))
        out += [met(o, "nero"), met(cilindro((48, -13, 42), (48, 13, 42), 4, 24, 0.6), "acciaio"), met(posa(tornito("t", [(0, 0), (6.4, 0), (7, 1), (7, 4), (0, 4)], 6), (48, -14, 42), _g(90, 0, 0)), "acciaio"), met(posa(tornito("t", [(0, 0), (6.4, 0), (7, 1), (7, 5), (0, 5)], 6), (48, 14, 42), _g(-90, 0, 0)), "acciaio")]
    return out


def estrattore_testine():
    """Forcella forgiata, leva e vite: la vite allarga dietro e la leva spinge il cono."""
    corpo = piastra([(-62, 8), (-30, 6), (40, 10), (78, 14), (84, 24), (78, 34), (40, 34), (6, 30), (-30, 20), (-62, 14)], -19, 19, "nero", 2.4)
    luce = estruso("luce", [(-70, -9), (-34, -9), (-26, 0), (-34, 9), (-70, 9)], -5, 60)
    sottrai(corpo, luce)
    leva_ = piastra([(-58, 40), (-52, 32), (-46, 40), (-20, 47), (30, 50), (78, 56), (84, 66), (76, 74), (30, 70), (-22, 60), (-50, 50)], -13, 13, "nero", 2.4)
    return [corpo, leva_, *[piastra([(2, 20), (22, 20), (24, 62), (16, 70), (6, 66)], *sorted((s * 14, s * 19)), "nero", 1.4) for s in (-1, 1)], cil((13, -23, 60), (13, 23, 60), 5.5, "acciaio"), *[dado((13, s * 19, 60), (13, s * 25, 60), 15) for s in (-1, 1)],
            filetto((66, 0, 16), (66, 0, 96), 7, 2), dado((66, 0, 94), (66, 0, 108), 17), girato([(7, 0), (12, 0), (13, 1), (13, 4), (12, 5), (7, 5)], "acciaio", 32, (66, 0, 72))]


def arretratore():
    """Due piastre: una si appoggia alle dita della pinza, l'altra la spinge la vite con la manovella."""
    return [piastra([(0, 6), (6, 6), (6, 74), (0, 74)], -32, 32, "acciaio", 1.2), piastra([(52, 6), (58, 6), (58, 74), (52, 74)], -32, 32, "acciaio", 1.2),
            *[cil((3, y, 40), (52, y, 40), 5, "acciaio") for y in (-22, 22)], filetto((6, 0, 40), (150, 0, 40), 8, 3), dado((58, 0, 40), (74, 0, 40), 24),
            lungo((146, 0, 40), (164, 0, 40), [(0, 0), (12, 0), (12, 18), (0, 18)], "nero"), cil((155, -48, 40), (155, 48, 40), 4.5, "acciaio"), *[cil((155, s * 46, 40), (155, s * 54, 40), 7.5, "nero") for s in (-1, 1)]]


def compressore_molle():
    """Due tiranti filettati, ognuno con una ganascia fissa e una mobile a doppio gancio, spine di sicurezza e testa esagonale."""
    out = []
    for y in (-62, 62):
        out += [filetto((8, y, 24), (330, y, 24), 8, 4), dado((330, y, 24), (350, y, 24), 21), lungo((330, y, 24), (324, y, 24), [(0, 0), (17, 0), (17, 5), (0, 6)], "acciaio"), cil((2, y, 24), (9, y, 24), 10, "acciaio")]
        for x, s in ((44, 1), (238, -1)):
            blocco = estruso("blocco", S.stondato(x - 19, x + 19, y - 17, y + 17, 6), 8, 40, 3)
            sottrai(blocco, cilindro((x - 30, y, 24), (x + 30, y, 24), 9, 32, 0))
            out.append(m(blocco, "rosso"))
            for k in (-1, 1):       # i due ganci che abbracciano la spira
                p = S.liscia([(x + s * 2, y + k * 10, 34), (x + s * 2, y + k * 21, 46), (x + s * 8, y + k * 25, 60), (x + s * 20, y + k * 25, 68), (x + s * 31, y + k * 25, 62), (x + s * 33, y + k * 25, 53)], 8)
                out.append(m(S.tubo(p, [9.5, 9, 8.5, 8, 7, 4.5], 20, 1.15, normale=(0, 1, 0)), "rosso", 50))
            out += [cil((x - s * 6, y - 27, 33), (x - s * 6, y + 27, 33), 3.2, "acciaio"), girato([(4, 0), (6, 1.5), (4, 3)], "acciaio", 24, (x - s * 6, y - 25, 33), (90, 0, 0))]
        out.append(lungo((20, y, 24), (28, y, 24), [(8.2, 0), (13, 0), (14, 1), (14, 7), (13, 8), (8.2, 8)], "nero"))
    return out


def compressore_valvole():
    """Morsetto a C: arco forgiato, bicchiere con le finestre dalla parte della molla, vite con la barretta e piattino dalla parte del fungo."""
    z = 16
    arco = [(196, 0, z), (222, 22, z), (226, 60, z), (204, 108, z), (150, 134, z), (80, 138, z), (18, 124, z), (-22, 88, z), (-34, 40, z), (-28, 10, z), (-14, 0, z)]
    out = [m(S.tubo(S.liscia(arco, 9), [11, 10, 9.5, 10.5, 11.5, 11.5, 10.5, 9.5, 9.5, 10, 11], 28, 1.35), "nero", 50)]
    b = tornito("bicchiere", [(0, 0), (12, 0), (13, 2), (13, 10), (16, 14), (16, 46), (13, 46), (13, 16), (0, 14)], 48)
    for a in (0, 180):
        sottrai(b, posa(estruso("finestra", S.stondato(5, 30, -8, 8, 3), 19, 40), (0, 0, 0), _g(0, 0, a)))
    out.append(m(posa(b, (-14, 0, z), _g(0, 90, 0)), "acciaio"))
    out += [lungo((178, 0, z), (214, 0, z), [(9, 0), (16, 0), (18, 2), (18, 34), (16, 36), (9, 36)], "nero"), filetto((104, 0, z), (268, 0, z), 8, 2.5), lungo((104, 0, z), (94, 0, z), [(0, 0), (9, 0), (15, 5), (15, 9), (14, 10), (0, 10)], "acciaio"), lungo((266, 0, z), (292, 0, z), [(0, 0), (11, 0), (12, 1), (12, 24), (10, 26), (0, 26)], "acciaio"),
            cil((279, -52, z), (279, 52, z), 4.5, "acciaio"), *[lungo((279, s * 48, z), (279, s * 58, z), [(0, 0), (6, 0), (7, 1.5), (7, 8), (5, 10), (0, 10)], "acciaio", 24) for s in (-1, 1)]]
    return out


# --- piccoli --------------------------------------------------------------------------------------------------------

def dime():
    """Dima delle camme fresata coi suoi bulloni, perno filettato per l'albero motore, chiave per il tenditore."""
    p = estruso("dima", [(0, -16), (118, -16), (124, -10), (124, 10), (118, 16), (56, 16), (50, 34), (18, 34), (12, 16), (0, 16), (-6, 10), (-6, -10)], 0, 11, 1.4)
    for x, y, r in ((12, 0, 4.5), (106, 0, 4.5), (34, 24, 4.5)):
        sottrai(p, cilindro((x, y, -5), (x, y, 30), r, 32, 0))
        sottrai(p, cilindro((x, y, 8), (x, y, 30), r + 3, 32, 0))
    sottrai(p, estruso("luce", S.stondato(38, 84, -7, 7, 5), -5, 30))
    out = [m(p, "acciaio", 25), *[q for x, y in ((12, 0), (106, 0)) for q in (dado((x, y, 11), (x, y, 17), 13), cil((x, y, 17), (x, y, 18), 6, "acciaio"))]]
    # perno dell'albero motore
    out += [lungo((-4, 62, 11), (150, 62, 11), [(0, 0), (3, 0), (4.6, 5), (4.6, 64), (6, 66), (6, 92), (0, 92)], "acciaio", 32), filetto((58, 62, 11), (96, 62, 11), 6.6, 1.8), dado((96, 62, 11), (106, 62, 11), 19), m(S.tubo([(x, 62, 11) for x in (104, 108, 114, 134, 146, 150)], [7, 10, 11, 10, 11, 8], 48, 1, 12, 0.1), "rosso", 40)]
    # chiave a due pioli per il tenditore
    k = estruso("chiave", S.stondato(-4, 150, -104, -84, 9), 0, 6, 1)
    return out + [m(k, "nero"), *[cil((x, -94, 4), (x, -94, 18), 3, "acciaio") for x in (8, 26)], m(estruso("presa", S.stondato(70, 152, -106, -82, 11), 0, 7.6, 1.8), "rosso")]


def cacciaspine():
    """Serie di cinque: punta calibrata, cono, fusto esagonale zigrinato e testa smussata."""
    out = []
    for k, r in enumerate((1.5, 2.0, 2.5, 3.0, 4.0)):
        y = k * 17
        e = 5.4 + r * 0.35
        out += [lungo((0, y, 7), (150, y, 7), [(0, 0), (r * 0.85, 0), (r, 0.4), (r, 52), (e * 0.86, 64), (e * 0.86, 68), (0, 68)], "acciaio", 28), m(posa(tornito("fusto", [(0, 0), (e, 1), (e, 72), (e * 0.75, 78), (0, 78)], 6), (66, y, 7), _g(0, 90, 0)), "nero", 20),
                *[lungo((82 + 3 * i, y, 7), (84 + 3 * i, y, 7), [(e * 0.8, 0), (e * 0.96, 0.4), (e * 0.96, 1.4), (e * 0.8, 1.8)], "nero", 24) for i in range(12)]]
    return out


def chiave_ghiera():
    """Mozzo con l'attacco quadro e tre bracci registrabili nelle guide, ognuno col gancio che prende il dente della ghiera."""
    c = tornito("mozzo", [(0, 34), (30, 34), (33, 37), (33, 47), (30, 50), (19, 52), (19, 66), (17, 68), (0, 68)], 56)
    sottrai(c, estruso("quadro", rettangolo(-6.45, 6.45, -6.45, 6.45), 52, 80))
    out = [m(c, "nero")]
    for a in (0, 120, 240):
        g = _g(0, 0, a)
        guida = estruso("guida", S.stondato(20, 88, -12, 12, 5), 36, 48, 1.4)
        sottrai(guida, estruso("asola", S.stondato(36, 80, -4, 4, 3.8), 20, 60))
        dito = posa(estruso("dito", [(42, 36), (42, 28), (74, 28), (76, 4), (82, 0), (88, 0), (88, 32), (84, 36)], -9, 9, 1.4), (0, 0, 0), _g(90, 0, 0))
        out += [m(posa(guida, (0, 0, 0), g), "nero"), m(posa(dito, (0, 0, 0), g), "acciaio"), m(posa(cilindro((60, 0, 30), (60, 0, 50), 4, 20, 0.4), (0, 0, 0), g), "acciaio"), m(posa(tornito("t", [(0, 0), (6.6, 0), (7.5, 1), (7.5, 6), (6.6, 7), (0, 7)], 6), (60 * math.cos(math.radians(a)), 60 * math.sin(math.radians(a)), 48)), "acciaio")]
    return out


def vaschetta():
    """Bacinella con il bordo arrotolato, il beccuccio per versare, i nervi sul fondo e due maniglie."""
    v = tornito("vasca", [(0, 0), (170, 0), (182, 4), (188, 12), (204, 98), (210, 104), (216, 104), (218, 99), (222, 100), (220, 108), (212, 111), (202, 107), (198, 98), (182, 14), (176, 9), (0, 6)], 72)
    out = [m(v, "nero", 50)]
    out += [girato([(r - 3, 5), (r - 1.5, 9), (r + 1.5, 9), (r + 3, 5)], "nero", 64) for r in (60, 120)]
    becco = estruso("becco", [(198, -34), (244, -7), (250, 0), (244, 7), (198, 34)], 84, 108, 3)
    sottrai(becco, posa(estruso("canale", [(180, -26), (238, -3), (262, 0), (238, 3), (180, 26)], 0, 40), (0, 0, 90)))
    out.append(m(becco, "nero"))
    for s in (-1, 1):
        out.append(m(S.tubo(S.liscia([(-46, s * 204, 100), (-34, s * 238, 104), (0, s * 246, 105), (34, s * 238, 104), (46, s * 204, 100)], 8), [7, 7], 18, 0.8), "nero", 50))
    return out
