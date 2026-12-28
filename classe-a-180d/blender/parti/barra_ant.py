"""Barra stabilizzatrice intera, coi gommini e le loro staffe, a ruota sollevata. Assi del disco. Forma dalle foto, larghezza e profondita' da catalogo."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import minuteria as M  # noqa: E402
import sospensione_ant as SO  # noqa: E402
from comune import chiudi, cilindro, estruso, fondi, materiale, rifinisci, sottrai, unisci, vesti  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from shapely.geometry import Point, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ID = "barra_ant"
P = SO.POSTI["barra"]
XA, YA = P["asse"]
XF, YF, ZF = P["fine"]
LARGO = ZF - SO.MEZZERIA                     # dalla mezzeria al foro della bielletta
BRACCIO = math.hypot(XF - XA, YF - YA)
AVANTI = ((XF - XA) / BRACCIO, (YF - YA) / BRACCIO, 0.0)
PIEGHE = [(0, 25), (44, 25), (86, 0), (345, 0), (418, 78), (486, 142), (LARGO, 200), (LARGO, BRACCIO - 24)]  # distanza dalla mezzeria, in avanti
BASE = SO.POSTI["piano_telaietto"][0]        # dove appoggiano le staffe


def dove(lato, avanti):
    return Vector((XA + AVANTI[0] * avanti, YA + AVANTI[1] * avanti, SO.MEZZERIA + lato))


def morbida(punti, giri=4):
    """Angoli arrotondati alla Chaikin, capi fermi."""
    for _ in range(giri):
        n = [punti[0]]
        for a, b in zip(punti, punti[1:]):
            n += [a * 0.75 + b * 0.25, a * 0.25 + b * 0.75]
        punti = n + [punti[-1]]
    return punti


def crea(variante="nuova"):
    q = M.quote(ID)
    nuova = variante == "nuova"
    r = q["diametro"] / 2
    linea = [(-a, b) for a, b in reversed(PIEGHE)] + PIEGHE[1:]
    tubo = M.tubo3d("tubo", [tuple(p) for p in morbida([dove(*p) for p in linea])], r, 24)
    # capi schiacciati, di taglio verso la ruota
    m = P["mezza_fine"]
    fine = unary_union([Point(BRACCIO, 0).buffer(15, 32), box(BRACCIO - 30, -14.5, BRACCIO, 14.5), box(BRACCIO - 44, -11, BRACCIO - 24, 11).buffer(-3).buffer(3)]).buffer(-4).buffer(4)
    for s in (-1, 1):
        t = estruso("capo", list(fine.simplify(0.05).exterior.coords)[:-1], -m, m, 1.2)
        a = Vector(AVANTI)
        z = Vector((0, 0, 1))
        t.data.transform(Matrix.Translation(Vector((XA, YA, SO.MEZZERIA + s * LARGO)) * 0.001) @ Matrix((a, z.cross(a), z)).transposed().to_4x4())
        fondi(tubo, t)
        c = dove(s * LARGO, BRACCIO)
        sottrai(tubo, cilindro((c.x, c.y, c.z - 20), (c.x, c.y, c.z + 20), q["foro"] / 2, 40, 0.1))
    vesti(tubo, materiale("vernice", (0.015, 0.015, 0.017) if nuova else (0.06, 0.05, 0.045), 0.0, 0.35))
    parti = [tubo]
    tela = materiale("gomma", (0.02, 0.02, 0.02) if nuova else (0.08, 0.075, 0.07), 0.0, 0.8)
    ferro = materiale("zinco", *M.ZINCO)
    mezzo = q["interasse_viti"] / 2
    for s in (-1, 1):
        z = SO.MEZZERIA + s * P["gommini"]
        rg = BASE - XA
        profilo = unary_union([Point(XA, YA).buffer(rg - 0.6, 48), box(XA, YA - rg + 0.6, BASE - 0.05, YA + rg - 0.6)])
        gomma = estruso_z(profilo, z - 21, z + 21, 0.8)
        sottrai(gomma, cilindro((XA, YA, z - 40), (XA, YA, z + 40), r + 0.02, 64, 0.1))
        vesti(gomma, tela)
        # fascia di lamiera sopra la gomma, con due orecchie
        fuori = unary_union([Point(XA, YA).buffer(rg + 2.0, 48), box(XA, YA - rg - 2.0, BASE, YA + rg + 2.0)])
        dentro = unary_union([Point(XA, YA).buffer(rg - 0.56, 48), box(XA, YA - rg + 0.56, BASE + 5, YA + rg - 0.56)])
        orecchie = box(BASE - 2.6, YA - mezzo - 13, BASE, YA + mezzo + 13)
        arco = unary_union([fuori, orecchie]).buffer(1.5).buffer(-1.5).difference(dentro).intersection(box(-999, -999, BASE - 0.02, 999))
        pezzi = [g for g in (arco.geoms if arco.geom_type == "MultiPolygon" else [arco])]
        assert len(pezzi) == 1, "la staffa e' un pezzo solo"
        staffa = estruso_z(pezzi[0], z - 14, z + 14, 0.4)
        for y in (YA - mezzo, YA + mezzo):
            sottrai(staffa, cilindro((BASE - 9, y, z), (BASE + 9, y, z), 5.6, 32, 0.1))
        vesti(staffa, ferro)
        parti += [gomma, staffa]
    for o in parti:
        chiudi(o)
    ogg = unisci(parti, ID)
    rifinisci(ogg, 40)
    return ogg


def estruso_z(area, z0, z1, smusso):
    return estruso("lastra", list(area.simplify(0.04).exterior.coords)[:-1], z0, z1, smusso)


if __name__ == "__main__":
    M.genera(ID, crea)
