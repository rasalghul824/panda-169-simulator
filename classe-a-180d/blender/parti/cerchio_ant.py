"""Cerchio in lega 6,5J x 16 ET 44. z=0 = faccia che appoggia sul disco, +Z = lato esterno. Un bullone e la valvola stanno a +X (in basso).

Canale tornito, mozzo con le sedi sferiche e dieci razze a coppie. Il disegno delle razze e' nostro, senza marchi.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import freno_ant as F  # noqa: E402
import minuteria as M  # noqa: E402
from comune import (MM, bmesh, bpy, chiudi, cilindro, come_fusione, estruso, fondi, materiale, posa, rettangolo, rifinisci, sottrai, tornito,  # noqa: E402
                    unisci, vesti)
from mathutils import Euler  # noqa: E402

ID = "cerchio_ant"
SEGMENTI = 192
FRONTE = 38.0  # faccia esterna del mozzo


def canale(q):
    """Sezione chiusa (r, z): lato gomma dal bordo esterno a quello interno, poi il ritorno dal lato del freno."""
    r, m, b, s, et = q["diametro_calettamento"] / 2, q["larghezza_canale"] / 2, q["altezza_bordo"], q["spessore_canale"], q["campanatura_et"]
    e = q["gioco_pinza"] - r  # pozzo, dal lato del freno
    gomma = [(r + b, m + 6.5), (r + b - 0.3, m + 3.2), (r + b - 2.5, m + 1), (r + 6, m), (r + 1.8, m - 0.8), (r, m - 3), (r - 1.5, m - 20), (r - 0.4, m - 22.5), (r - 2.3, m - 27.5),
             (r - 17.3, 48), (r - 17.3, 2), (r - 9.5, -10), (r - 6, -50), (r - 1.6, -(m - 25)), (r - 0.4, -(m - 22.5)), (r - 1.5, -(m - 20)), (r, -(m - 3)), (r + 1.8, -(m - 0.8)),
             (r + 6, -m), (r + b - 2.5, -(m + 1)), (r + b - 0.3, -(m + 3.2)), (r + b, -(m + 6))]
    freno = [(r + b - 1, -(m + 8)), (r + b - 4, -(m + 8.6)), (r + 6, -(m + 7.6)), (r - 1, -(m + 5)), (r - 1.5 - s, -(m - 4)), (r - 1.6 - s, -(m - 25)), (r - 6 - s, -50), (r - 9.5 - s, -9),
             (r + e, 3.5), (r + e, 52), (r - 11 - s, 55.5), (r - 11.5 - s, 60), (r - 10.5 - s, m - 7), (r - 1, m + 6), (r + 5, m + 9), (r + b - 4, m + 9.5), (r + b - 1, m + 9)]
    return [(x, z - et) for x, z in gomma + freno]


def razza(verso):
    """Una razza lungo +X: sezione a trapezio smussato, piu' larga alle due estremita'. verso = da che lato della coppia sta."""
    bm, giri = bmesh.new(), []
    n = 18
    for i in range(n + 1):
        t = i / n
        x = 52 + (199 - 52) * t
        y = verso * (15.5 + 17.5 * t ** 1.15)
        largo = 27.0 + 5.0 * (1 - t) ** 3 + 13.0 * max(0.0, (t - 0.72) / 0.28) ** 2
        dietro = 17.2
        davanti = 36.0 + 8.0 * t ** 1.6
        a, d = largo / 2, largo / 2 - 3.6
        sez = [(-a, dietro + 2), (-a + 2, dietro), (a - 2, dietro), (a, dietro + 2), (a - 0.8, davanti - 5), (d, davanti - 1.2), (d - 2.5, davanti), (-d + 2.5, davanti), (-d, davanti - 1.2), (-a + 0.8, davanti - 5)]
        giri.append([bm.verts.new((x * MM, (y + p) * MM, z * MM)) for p, z in sez])
    bm.faces.new(giri[0])
    bm.faces.new(giri[-1])
    for g, h in zip(giri, giri[1:]):
        for k in range(len(g)):
            j = (k + 1) % len(g)
            bm.faces.new((g[k], g[j], h[j], h[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("razza")
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new("razza", mesh)
    bpy.context.scene.collection.objects.link(o)
    return o


def crea(variante="nuovo"):
    q = M.quote(ID)
    rf, ip, n = q["diametro_foro_centrale"] / 2, q["interasse_fori"] / 2, int(q["numero_fori"])
    rm, rc = q["diametro_mozzo_cerchio"] / 2, q["diametro_coprimozzo"] / 2
    # Grezzo: mozzo e razze, coi raccordi della fusione. Il mozzo e' piu' spesso del dovuto: poi si spiana.
    corpo = tornito("corpo", [(0, -2.5), (rm - 3, -2.5), (rm, 1), (rm + 1, 18), (rm, FRONTE - 13), (rm - 4, FRONTE - 5), (rm - 13, FRONTE), (0, FRONTE)], 128)
    for i in range(n):
        for v in (-1, 1):
            fondi(corpo, posa(razza(v), (0, 0, 0), Euler((0, 0, 2 * math.pi * (i + 0.5) / n))))
        a = 2 * math.pi * (i + 0.5) / n  # fazzoletto tra le due razze della coppia
        fondi(corpo, posa(estruso("fazzoletto", rettangolo(60, 104, -15, 15), 17.6, 31.0, 1.5), (0, 0, 0), Euler((0, 0, a))))
    come_fusione(corpo, 1.3, 7, 34000)
    # Lavorazioni del mozzo: faccia d'appoggio, foro centrale, sede del coprimozzo, sedi sferiche.
    sottrai(corpo, tornito("faccia", [(0, -20), (rm + 20, -20), (rm + 20, 0), (0, 0)], 128))
    sottrai(corpo, tornito("centro", [(0, -10), (rf + 6, -10), (rf + 0.9, -0.4), (rf, 0.9), (rf, 19), (rc - 2, 21), (rc, 22.5), (rc, 60), (0, 60)], 128))
    for i in range(n):  # alleggerimenti dietro, tra un bullone e l'altro
        a = 2 * math.pi * (i + 0.5) / n
        sottrai(corpo, cilindro((ip * math.cos(a), ip * math.sin(a), -9), (ip * math.cos(a), ip * math.sin(a), 9), 13, 40, 2))
    t, rs, rp, rv = F.POSTI["sede_bullone"], q["raggio_sfera_sede"] + 0.02, q["diametro_sede"] / 2, q["diametro_foro_bullone"] / 2
    cz = t + math.sqrt(q["raggio_sfera_sede"] ** 2 - (M.quote("bullone_ruota")["diametro_filetto"] / 2) ** 2)
    raggi = [rv + (13.2 - rv) * k / 8 for k in range(9)]
    sfera = [(x, cz - math.sqrt(rs * rs - x * x)) for x in raggi]
    for i in range(n):
        a = 2 * math.pi * i / n
        sottrai(corpo, posa(tornito("sede", [(0, -10), (rv + 6, -10), (rv + 0.8, -0.5), (rv, 0.8), *sfera, (rp, sfera[-1][1] + 1.6), (rp, FRONTE - 0.9), (rp + 6, FRONTE + 5), (0, FRONTE + 5)], 64), (ip * math.cos(a), ip * math.sin(a), 0)))
    # Canale. Le razze entrano nella parete: quello che sporge dal lato gomma si toglie prima di unirli.
    profilo = canale(q)
    fuori = profilo[:22]
    sottrai(corpo, tornito("aria", [(x - 1.0, z) for x, z in [(fuori[0][0], 80), *fuori[:12]]] + [(300, fuori[11][1]), (300, 80)], SEGMENTI))
    can = tornito("canale", profilo, SEGMENTI)
    fondi(can, corpo)
    r0, z0, g = F.POSTI["valvola"]
    g = math.radians(g)
    asse = lambda k: (r0 - k * math.sin(g), 0, z0 + k * math.cos(g))  # noqa: E731
    sottrai(can, cilindro(asse(-12), asse(12), q["diametro_foro_valvola"] / 2, 40))
    sottrai(can, cilindro(asse(-0.1), asse(45), 9.0, 40, 0.1))  # spianatura e gola: ci passano dado e pompa
    if variante == "storto":  # bordo interno piegato da una buca: e' li' che si piegano quasi sempre
        for v in can.data.vertices:
            x, y, z = (k * 1000 for k in v.co)
            r, ang = math.hypot(x, y), math.atan2(y, x)
            if z < -95:
                k = math.exp(-((ang + 0.9) / 0.20) ** 2) * min((-95 - z) / 30, 1)
                v.co.x -= 0.011 * k * x / r
                v.co.y -= 0.011 * k * y / r
    vesti(can, materiale("vernice", (0.62, 0.63, 0.64), 0.6, 0.35))
    chiudi(can)
    tappo = tornito("tappo", [(0, 24), (rc - 6, 24), (rc - 6, 22.8), (rc - 0.25, 22.8), (rc - 0.25, 37), (rc - 1.4, 38.4), (rc - 7, 39.2), (rc - 9, 38.4), (0, 39.4)], 96)
    vesti(tappo, materiale("tappo", (0.03, 0.03, 0.03), 0, 0.4))
    chiudi(tappo)
    ogg = unisci([can, tappo], ID)
    rifinisci(ogg, 38)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
