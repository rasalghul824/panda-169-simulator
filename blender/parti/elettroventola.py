"""Elettroventola: telaio di plastica dietro il radiatore, motore elettrico, ventola a sette pale. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from raffreddamento import A, ACCIAIO_SCURO, AV, DIETRO_VASCHETTE, DX, IND, LARGA, MASSA, MEZZA_H, PLASTICA_NERA, Point, QV, R_VENTOLA, SU, SX, VENTOLA, VITI_VENTOLA, Y_DX, Y_SX, Z_TELAIO, asta, b, blocco, box, cil, finito, fondi, genera, giro, meno, piastra, quote, scatola, somma, unary_union, Vector, MM, LineString  # noqa: E402

ID = "elettroventola"


def crea(variante="nuova"):
    import math
    q = quote(ID)
    C, z0, zf = Vector((VENTOLA.x, VENTOLA.y, 0)), Z_TELAIO + 0.05, Z_TELAIO + q["profondita_telaio"]
    rf, rm = R_VENTOLA + 5.0, q["diametro_motore"] / 2
    # Telaio: lastra coi quattro orecchi, convogliatore, tre razze verso il motore. Piano (y, su) attorno alla ventola.
    p = lambda v: (v.y - C.y, C.x - v.x)  # noqa: E731
    giu, su_ = -MEZZA_H + 4, MEZZA_H - 4
    quadro = box(Y_SX + LARGA / 2 + 4 - C.y, giu, Y_DX - LARGA / 2 - 4 - C.y, su_).buffer(-12).buffer(12)
    orecchi = [LineString([p(v), (p(v)[0] + (22 if v.y < C.y else -34), p(v)[1])]).buffer(10, 16) for v in VITI_VENTOLA]
    # Fori per l'aria che in marcia non passa dalla ventola.
    finestre = [box(rf + 26, u, min(rf + 118, Y_DX - LARGA / 2 - 18 - C.y), u + 44).buffer(-6).buffer(6) for u in (-130, -72, 28, 86)]
    lastra = lambda s, z, h, sm=0.4: _lastra(s, C, z, h, sm)  # noqa: E731
    telaio = lastra(unary_union([quadro] + orecchi).difference(Point(0, 0).buffer(rf + 1.2, 48)).difference(unary_union(finestre)), z0, 2.9)
    fondi(telaio, giro([(rf - 0.02, z0), (rf + 2.5, z0), (rf + 2.5, zf), (rf - 0.02, zf)], C, IND, 96))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        e, t = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        lato = lambda r, m: (e[0] * r + t[0] * m, e[1] * r + t[1] * m)  # noqa: E731
        fondi(telaio, _lastra([lato(rm + 1, -9), lato(rf + 1.5, -7), lato(rf + 1.5, 7), lato(rm + 1, 9)], C, zf - 7, 6.9, 0.6))
    fondi(telaio, giro([(rm + 0.05, zf - 12), (rm + 5, zf - 12), (rm + 5, zf + 8), (rm + 0.05, zf + 8)], C, IND, 64))
    # Resistenza della prima velocita' e connettore.
    fondi(telaio, blocco((C.x - 95, C.y + rf + 40, z0 + 8), (14, 22, 8), 1.5))
    meno(telaio, [asta(v + AV * 12, v + IND * 12, 3.4, 32, 0.1) for v in VITI_VENTOLA])
    bruciata = variante != "nuova"
    motore = giro([(0, zf - 10), (rm - 4, zf - 10), (rm, zf - 6), (rm, zf + 24), (rm - 3, zf + 27), (16, zf + 27), (14, zf + 35), (0, zf + 35)], C, IND, 64)
    zv = z0 + 21.0          # piano di mezzo delle pale
    fondi(motore, asta((C.x, C.y, zv - 6), (C.x, C.y, zf - 5), 4, 24, 0.2))
    girante = giro([(4.05, zv - 16), (38, zv - 16), (46, zv - 9), (46, zv + 12), (43, zv + 12), (43, zv - 6), (4.05, zv - 6)], C, IND, 64)
    for k in range(int(q["pale"])):
        fondi(girante, _pala(C, zv, 2 * math.pi * k / q["pale"]))
    fondi(girante, giro([(R_VENTOLA - 2.6, zv - 9), (R_VENTOLA, zv - 9), (R_VENTOLA, zv + 9), (R_VENTOLA - 2.6, zv + 9)], C, IND, 96))
    grigio = ((0.32, 0.32, 0.33), 1.0, 0.4) if not bruciata else ((0.17, 0.12, 0.09), 0.5, 0.8)
    return finito(ID, [(telaio, "telaio", PLASTICA_NERA), (motore, "motore", grigio), (girante, "girante", ((0.07, 0.07, 0.075), 0.0, 0.45))])


def _lastra(s, C, z, h, smusso):
    """Sagoma (destra, su) attorno a C, spessa h da z all'indietro."""
    from shapely.geometry import Polygon
    s = Polygon(s) if not hasattr(s, "exterior") else s
    s = s.simplify(0.02)
    o = piastra(list(s.exterior.coords)[:-1], (C.x, C.y, z), DX, SU, h, smusso)
    for buco in s.interiors:
        meno(o, [piastra(list(buco.coords)[:-1], (C.x, C.y, z - 2), DX, SU, h + 4, 0)])
    return o


def _pala(C, z, a0):
    """Pala svergolata: larga e piatta fuori, piu' ripida al mozzo. Mesh chiusa a sezioni."""
    import math

    import bmesh
    import bpy
    bm, giri = bmesh.new(), []
    for i in range(9):
        r = 44.5 + (R_VENTOLA - 1.2 - 44.5) * i / 8
        largo, piega, spess = 50 + 22 * i / 8, math.radians(30 - 15 * i / 8), 2.4
        a = a0 + 0.22 * (i / 8) ** 1.5          # pala a scimitarra
        giro_ = []
        for m, s in ((-0.5, 0), (-0.25, 0.5), (0, 0.5), (0.25, 0.5), (0.5, 0), (0.25, -0.5), (0, -0.5), (-0.25, -0.5)):
            u = largo * m * math.cos(piega) - spess * s * math.sin(piega)
            w = largo * m * math.sin(piega) + spess * s * math.cos(piega)
            t = a + u / r
            giro_.append(bm.verts.new(b(Vector((C.x - r * math.sin(t), C.y + r * math.cos(t), z + w))) * MM))
        giri.append(giro_)
    n = len(giri[0])
    for g in (giri[0], giri[-1]):       # estremita' a spicchi: un poligono solo taglierebbe la curva
        for spicchio in ((0, 1, 7), (1, 2, 6, 7), (2, 3, 5, 6), (3, 4, 5)):
            bm.faces.new([g[k] for k in spicchio])
    for g, h in zip(giri, giri[1:]):
        for k in range(n):
            bm.faces.new((g[k], g[(k + 1) % n], h[(k + 1) % n], h[k]))
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("pala")
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new("pala", mesh)
    bpy.context.scene.collection.objects.link(o)
    return o


if __name__ == "__main__":
    genera(ID, crea)
