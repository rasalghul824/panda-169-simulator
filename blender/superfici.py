"""Superfici dell'abitacolo comuni a cellula, porte e interni: fiancata, tetto, parabrezza, portellone. Coordinate dell'auto, come blender/scocca.py: x = basso, y = verso la ruota destra, z = indietro. Qui `su` = -x, `d` = distanza dalla mezzeria.

Di catalogo ci sono solo larghezza, altezza, lunghezza e passo dell'auto. Tutte le superfici sono ipotesi tenute dentro quelle misure.
Le lastre qui sono spesse in una direzione sola (di lato per le fiancate, indietro per il portellone): cosi' pelle, vani e vetri restano paralleli e non si incrociano mai.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
import bpy  # noqa: E402
import bmesh  # noqa: E402
from carrozzeria import A, AV, DX, FELTRO, FINE_COFANO, GIOCO, GIU, IND, M, PLASTICA_NERA, SU, SX, TINTA, VERNICE, ZINCATO, asta, b, blocco, bordo, dado_saldato, filettato, finito, fondi, foro, genera, guscio, lin, liscio, meno, piastra, quote, scatola, somma, verso_y  # noqa: E402,F401
from comune import interseca  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from shapely import affinity  # noqa: E402,F401
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402,F401

NERO_TELAIO = ((0.05, 0.05, 0.055), 0.0, 0.5)


def vetro(nome="vetro", colore=(0.45, 0.62, 0.62), alfa=0.28):
    """Materiale trasparente: si vede l'abitacolo."""
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*colore, 1)
    p.inputs["Roughness"].default_value = 0.05
    p.inputs["Alpha"].default_value = alfa
    m.surface_render_method = "BLENDED"
    return m


# --- Fiancata ---------------------------------------------------------------------------------------------------------
SPALLA = (790.0, 835.0)                             # sotto la lamiera piena, sopra i vetri
RAGGIO_VETRO = 1970.0                               # i vetri delle porte sono un arco: scendono girando su se stessi
SU_VETRO, Y_VETRO = 560.0, 78.0                     # dove l'arco e' verticale


def y_vetro(su):
    return Y_VETRO - RAGGIO_VETRO + math.sqrt(RAGGIO_VETRO ** 2 - (su - SU_VETRO) ** 2)


def pelle(z, su):
    """y della faccia esterna della fiancata destra."""
    basso, alto = 111.0 - 4e-5 * (su - 330.0) ** 2, y_vetro(max(su, SU_VETRO)) + 16.0
    y = basso + (alto - basso) * liscio(su, *SPALLA)
    return y - 27.0 * (max(0.0, z - 2250.0) / 490.0) ** 2


# --- Tetto e parabrezza -----------------------------------------------------------------------------------------------
MEZZO_TETTO = 590.0
SU_TETTO = 1304.0                                   # 1540 mm da terra, con la scocca abbassata di 39 e la gomma da 275


def tetto(z, d):
    return SU_TETTO - (1.02e-4 if z < 1500 else 4.0e-5) * (z - 1500.0) ** 2 - 26.0 * (d / MEZZO_TETTO) ** 2


CURVA = 46.0 / 620.0 ** 2                           # il parabrezza arretra verso i lati
BASE_P = (790.0, 222.0)                             # su, z del bordo basso in mezzeria: piu' avanti lo tocca il cofano che si apre
PENDE_P = 0.73


def z_parabrezza(su, d):
    return BASE_P[1] + (su - BASE_P[0]) / PENDE_P + CURVA * d * d


def davanti_tetto(d):
    return 869.0 + CURVA * d * d


def dietro_tetto(d):
    return 2672.0 - 30.0 * (d / 560.0) ** 2


def cima_fianco(z):
    return tetto(z, MEZZO_TETTO) - 22.0


def lato_parabrezza(su):
    """Mezza larghezza del vetro a quell'altezza: arriva 14 mm dentro la pelle."""
    return pelle(500.0, su) - M - 14.0


def orlo_montante():
    """Bordo del montante contro il parabrezza: [(z, su)]."""
    return [(z_parabrezza(su, lato_parabrezza(su)) + 17.0, su) for su in lin(792.0, 1236.0, 24)]


# --- Portellone -------------------------------------------------------------------------------------------------------
P_BASSO, P_ALTO = 592.0, 1226.0                     # altezze del portellone in mezzeria
_profilo = [(400.0, 2806.0), (590.0, 2812.0), (720.0, 2812.0), (900.0, 2792.0), (1000.0, 2769.0), (1230.0, 2692.0), (1300.0, 2668.0)]


def z_portellone(su, d):
    p = _profilo
    k = max(0, min(len(p) - 2, sum(su >= q[0] for q in p) - 1))
    # Hermite tra i punti: nessuno spigolo.
    m = [(p[min(i + 1, len(p) - 1)][1] - p[max(i - 1, 0)][1]) / (p[min(i + 1, len(p) - 1)][0] - p[max(i - 1, 0)][0]) for i in (k, k + 1)]
    h = p[k + 1][0] - p[k][0]
    t = (su - p[k][0]) / h
    z = (2 * t ** 3 - 3 * t * t + 1) * p[k][1] + (t ** 3 - 2 * t * t + t) * h * m[0] + (3 * t * t - 2 * t ** 3) * p[k + 1][1] + (t ** 3 - t * t) * h * m[1]
    return z - 34.0 * (d / 640.0) ** 2


def mezzo_portellone(su):
    return 630.0 - 72.0 * liscio(su, 955.0, 1235.0)


# --- Lastre -----------------------------------------------------------------------------------------------------------
def tra(prima, dopo):
    """Solido chiuso tra due griglie uguali di punti dell'auto."""
    nu, nv = len(prima), len(prima[0])
    bm = bmesh.new()
    g = [[[bm.verts.new(b(p) * 0.001) for p in r] for r in q] for q in (prima, dopo)]
    for q in g:
        for i in range(nu - 1):
            for j in range(nv - 1):
                bm.faces.new((q[i][j], q[i + 1][j], q[i + 1][j + 1], q[i][j + 1]))
    giro = [(i, 0) for i in range(nu)] + [(nu - 1, j) for j in range(1, nv)] + [(i, nv - 1) for i in range(nu - 2, -1, -1)] + [(0, j) for j in range(nv - 2, 0, -1)]
    for (i, j), (k, l) in zip(giro, giro[1:] + giro[:1]):
        bm.faces.new((g[0][i][j], g[0][k][l], g[1][k][l], g[1][i][j]))
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("lastra")
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new("lastra", mesh)
    bpy.context.scene.collection.objects.link(o)
    return o


def _semplice(poly):
    p = poly.simplify(0.05)
    return [q for q in p.exterior.coords[:-1]]


class Fianco:
    """Lastra che segue la fiancata destra. Contorni in (z, su), profondita' verso l'abitacolo."""

    @staticmethod
    def lastra(p0, p1, poly):
        z0, s0, z1, s1 = poly.bounds
        zz, ss = lin(z0 - 7.3, z1 + 7.3, max(6, int((z1 - z0) / 45) + 2)), lin(s0 - 6.7, s1 + 6.7, max(8, int((s1 - s0) / 22) + 3))
        return tra(*[[[A(s, pelle(z, s) - p, z) for s in ss] for z in zz] for p in (p0, p1)])

    @staticmethod
    def prisma(poly):
        return piastra(_semplice(poly), (0, 330.0, 0), IND, SU, 860.0, 0)


class Dietro:
    """Lastra che segue il portellone. Contorni in (d, su), profondita' in avanti."""

    @staticmethod
    def lastra(p0, p1, poly):
        d0, s0, d1, s1 = poly.bounds
        dd, ss = lin(d0 - 7.3, d1 + 7.3, max(9, int((d1 - d0) / 60) + 2)), lin(s0 - 6.7, s1 + 6.7, max(8, int((s1 - s0) / 22) + 3))
        return tra(*[[[A(s, M + d, z_portellone(s, d) - p) for s in ss] for d in dd] for p in (p0, p1)])

    @staticmethod
    def prisma(poly):
        return piastra([(d + M, s) for d, s in _semplice(poly)], (0, 0, 2400.0), DX, SU, 700.0, 0)


def ritaglio(sup, poly, p0, p1):
    o = sup.lastra(p0, p1, poly)
    interseca(o, sup.prisma(poly))
    return o


def scatolato(sup, poly, prof, s, gradini=(), fori=(), stretto=None):
    """Guscio di lamiera chiuso: pelle, controlamiera e bordi. gradini = [(contorno, profondita')] battute aperte verso fuori, fori = contorni passanti.
    stretto = (contorno, profondita'): da li' in dentro il pezzo e' piu' piccolo, come una porta che deve uscire girando."""
    o = ritaglio(sup, poly, 0, prof)
    vano = ritaglio(sup, poly.buffer(-s, join_style=2), s, prof - s)
    for g, p in gradini:
        for x, k in ((o, 0.0), (vano, s)):
            u = sup.lastra(-40.0, p + k, g.buffer(k))
            interseca(u, sup.prisma(g.buffer(k)))
            meno(x, [u])
    if stretto:
        g, p = stretto
        for x, k in ((o, 0.0), (vano, s)):
            u = sup.lastra(p - k, prof + 40.0, poly.buffer(30.0))
            meno(u, [sup.prisma(g.buffer(-k))])
            meno(x, [u])
    for f in fori:
        meno(o, [sup.prisma(f)])
        meno(vano, [sup.prisma(f.buffer(s))])
    return meno(o, [vano])


def tondo(poly, r):
    return poly.buffer(-r).buffer(2 * r).buffer(-r)


# --- Contorni della fiancata ------------------------------------------------------------------------------------------
RUOTA_P = (2299.0, 45.0, 325.0)                     # z, su, raggio dell'arco posteriore: passo di 2299 mm dal libretto
SOTTO_PORTA = 30.0
Z_CERNIERE = (420.0, 1349.0)                        # asse delle cerniere: porta davanti, porta dietro
Y_CERNIERE = 96.0
SU_CERNIERE = (160.0, 470.0)
DZ = Z_CERNIERE[1] - Z_CERNIERE[0]
PORTA = 50.0                                        # spessore delle porte
_orlo = orlo_montante()


def _arco(giu=0.0):
    z, su, r = RUOTA_P
    return Point(z, su).buffer(r + giu, 48)


def contorno_porta_ant():
    alto = [(z, su - 62.0) for z, su in _orlo if z > 420 and su - 62.0 < cima_fianco(z) - 38.0]
    p = [(409.0, SOTTO_PORTA), (409.0, alto[0][1] - 6.0), *alto, (alto[-1][0] + 36.0, cima_fianco(alto[-1][0] + 36.0) - 36.0), (1330.0, cima_fianco(1330.0) - 36.0), (1330.0, SOTTO_PORTA)]
    return tondo(Polygon(p), 14.0)


def contorno_porta_post():
    p = [(1338.0, SOTTO_PORTA), (1338.0, cima_fianco(1338.0) - 36.0), (1990.0, cima_fianco(1990.0) - 36.0), (2050.0, 1120.0), (2058.0, 830.0), (2058.0, SOTTO_PORTA)]
    return tondo(Polygon(p).difference(_arco(26.0)), 14.0)


PORTE = {"ant": contorno_porta_ant(), "post": contorno_porta_post()}


def finestra(quale):
    return tondo(PORTE[quale].buffer(-40.0).intersection(box(545.0 if quale == "ant" else 0, 846.0, 3000, 1300)), 12.0)     # davanti resta il triangolo dello specchio


FISSO = tondo(Polygon([(2112.0, 880.0), (2104.0, 1120.0), (2070.0, 1172.0), (2330.0, 1160.0), (2420.0, 880.0)]).intersection(box(2098, 880, 2500, 1200)), 18.0)     # vetrino dietro la porta


def contorno_fiancata():
    p = [(326.0, bordo(326.0) + 4.0), *[(z, su) for z, su in _orlo if z > 326.0]]
    p += [(z, cima_fianco(z)) for z in lin(_orlo[-1][0] + 14.0, 2600.0, 40)]
    p += [(2600.0, 592.0), (2560.0, 592.0), (2560.0, 180.0), (2300.0, 100.0), (1955.0, -45.0), (404.0, -45.0), (404.0, bordo(404.0) + 4.0)]
    return Polygon(p).buffer(0).difference(_arco())


SPORTELLO = Point(2126.0, 647.0)                    # sulla bocca del serbatoio, solo a destra


# Portellone
def contorno_portellone():
    p = [(mezzo_portellone(su), su) for su in lin(P_BASSO + 4.0, 1212.0, 24)]
    p += [(d, tetto(dietro_tetto(d), d) - 23.0) for d in lin(552.0, 0.0, 12)]
    return tondo(Polygon(p + [(-d, su) for d, su in p[::-1]]).buffer(0), 16.0)


def finestra_portellone():
    p = [(mezzo_portellone(su) - 62.0, su) for su in lin(885.0, 1185.0, 12)]
    return tondo(Polygon(p + [(-d, su) for d, su in p[::-1]]), 34.0)
