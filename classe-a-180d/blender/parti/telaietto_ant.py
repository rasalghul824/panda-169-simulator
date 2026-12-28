"""Telaietto anteriore intero, a ruota sollevata. Assi del disco (-X = alto, +Y = avanti, +Z = ruota destra). Forma dalle foto del pezzo vero, altezze stimate.

Si costruisce la meta' destra, si specchia e si uniscono. Nel modello e' pieno; quello vero e' di due lamiere.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import bpy  # noqa: E402
import minuteria as M  # noqa: E402
import sospensione_ant as SO  # noqa: E402
from comune import accorpa, chiudi, cilindro, come_fusione, estruso, fondi, materiale, posa, rettangolo, rifinisci, sottrai, vesti  # noqa: E402
from mathutils import Matrix  # noqa: E402
from shapely.geometry import Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ID = "telaietto_ant"
SU, GIU = SO.POSTI["piano_telaietto"]
XB, YB, ZB = SO.POSTI["braccio"]["anteriore"]
MZ = SO.MEZZERIA
PARETE = 5.0


def piastra(area, x0, x1, smusso=3.0):
    """Sagoma (y, distanza dalla mezzeria) tra due altezze."""
    from shapely.affinity import translate
    return M.fascia(translate(area, 0, MZ), "x", x0, x1, smusso)


def meta(q, qs):
    """Grezzo della meta' destra."""
    lato = ZB - MZ
    dietro = Polygon([(20, -2), (20, 318), (-60, 316), (-130, 312), (-215, 326), (-335, 326), (-400, 314), (-446, 268), (-470, 214), (-470, -2)]).buffer(-18).buffer(18)
    ogg = piastra(dietro, SU, GIU, 5)
    # davanti: trave bassa e larga, bordo incavato
    davanti = Polygon([(-58, -2), (-46, 292), (52, 296), (74, 286), (112, 268), (96, 200), (92, -2)]).buffer(-10).buffer(10)
    fondi(ogg, piastra(davanti, SU + 3, 52, 9))
    orecchio = Polygon([(-20, 280), (40, 300), (56, 386), (108, 402), (126, 424), (168, 424), (168, 398), (152, 340), (112, 262), (60, 250)]).buffer(-7).buffer(7)
    fondi(ogg, piastra(orecchio, SU + 1, 26, 5))
    fondi(ogg, piastra(box(116, 412, 172, 426), -58, 30, 3))
    # scatola del silent block davanti
    y0, y1 = YB - qs / 2, YB + qs / 2
    fondi(ogg, piastra(box(y0 - 7, lato - 52, y1 + 7, lato + 40), SU + 2, XB + 40, 6))
    # corno: sale verso il longherone
    xc, yc, zc = SO.POSTI["corno_telaietto"]
    lc = zc - MZ
    punti = [(8, -78, 262), (-14, -84, 290), (-46, -92, 318), (-84, -97, 344), (-116, -99, lc - 14), (-134, yc, lc - 2)]
    corno = M.tubo3d("corno", [(x, y, z + MZ) for x, y, z in punti], 33, 10)
    fondi(ogg, corno)
    fondi(ogg, cilindro((xc + 0.6, yc, zc), (xc + 34, yc, zc), 30, 40, 3))
    # rilievi stampati: nervature sopra e sotto
    fondi(ogg, piastra(Polygon([(-60, -2), (-60, 235), (-84, 262), (-104, 262), (-92, 225), (-92, -2)]).buffer(-6).buffer(6), SU - 11, SU + 6, 6))
    fondi(ogg, piastra(Polygon([(-400, -2), (-400, 200), (-425, 218), (-444, 200), (-444, -2)]).buffer(-6).buffer(6), SU - 7, SU + 6, 5))
    fondi(ogg, piastra(Polygon([(-120, 232), (-120, 262), (-392, 246), (-392, 232)]).buffer(-5).buffer(5), GIU - 6, GIU + 9, 5))
    fondi(ogg, piastra(Point(-32, 0).buffer(52, 40), 48, 60, 5))
    for y, l in ((-122, 292), (-268, 222), (-60, 285)):
        fondi(ogg, piastra(Point(y, l).buffer(15, 24), GIU - 4, GIU + 5, 3) if l != 222 else piastra(Point(y, l + 22).buffer(17, 24), SU - 6, SU + 4, 3))
    # finestre
    for f in (Polygon([(-142, 104), (-142, 180), (-188, 216), (-352, 214), (-352, 78), (-306, 58), (-196, 72)]).buffer(-14).buffer(14), Polygon([(-196, -40), (-196, 40), (-288, 22), (-288, -40)]).buffer(-6).buffer(6)):
        sottrai(ogg, piastra(f, -90, 90, 0))
    # canale davanti e scarichi sotto la trave
    sottrai(ogg, piastra(Polygon([(-24, 60), (-24, 236), (70, 250), (62, 60)]).buffer(-14).buffer(14), 43, 80, 3))
    sottrai(ogg, piastra(Polygon([(-20, 70), (-20, 240), (66, 246), (56, 70)]).buffer(-14).buffer(14), SU - 20, SU + 12, 3))
    return ogg


def crea(variante="nuovo"):
    q = M.quote(ID)
    qb, qv = M.quote("braccio_ant"), M.quote("vite_braccio_ant")
    nuovo = variante == "nuovo"
    ogg = meta(q, qb["lunghezza_silent_ant"])
    altra = ogg.copy()
    altra.data = ogg.data.copy()
    bpy.context.scene.collection.objects.link(altra)
    altra.data.transform(Matrix.Translation((0, 0, 2 * MZ * 0.001)) @ Matrix.Diagonal((1, 1, -1, 1)))
    altra.data.flip_normals()
    fondi(ogg, altra)
    come_fusione(ogg, 2.6, 9, 60000)
    vesti(ogg, materiale("vernice", (0.014, 0.014, 0.016) if nuovo else (0.05, 0.045, 0.04), 0.0, 0.35))
    nudo = materiale("zinco", *M.ZINCO)

    def taglia(u, mat=None):
        vesti(u, mat or ogg.data.materials[0])
        sottrai(ogg, u)

    lato, meza = ZB - MZ, qb["lunghezza_silent_ant"] / 2
    y0, y1 = YB - meza, YB + meza
    barra, qvb = SO.POSTI["barra"], M.quote("vite_barra_ant")
    qvs = M.quote("vite_staffa_braccio_ant")
    for s in (1, -1):
        def z(l):
            return MZ + s * l

        def scatola(x0, x1, a, b, l0, l1):
            return estruso("vano", rettangolo(x0, x1, a, b), *sorted((z(l0), z(l1))), 0)
        taglia(scatola(XB - 40.5, XB + 80, y0, y1, lato - 46, lato + 90))
        # fori della vite davanti; dietro il dado imprigionato
        taglia(cilindro((XB, y1 - 5, z(lato)), (XB, y1 + 60, z(lato)), 7.4, 40, 0.1))
        dado = cilindro((XB, y0 + 0.0, z(lato)), (XB, y0 - 21, z(lato)), 13.5, 6, 0.8)
        vesti(dado, nudo)
        fondi(ogg, dado)
        testa = y1 + PARETE
        taglia(cilindro((XB, testa, z(lato)), (XB, testa + 80, z(lato)), 17.5, 48, 0.1), nudo)
        f = M.femmina(qv["diametro_filetto"] / 2 + 0.1, qv["passo_filetto"], -qv["lunghezza"] - 6, -(testa - y0) + 3, -qv["lunghezza"] + M.FASE)
        SO.lungo_verso(f, (XB, testa, z(lato)), (0, 1, 0))
        taglia(f, nudo)
        # viti della staffa dietro, da sotto
        for y, zz in SO.POSTI["viti_staffa_braccio"]:
            l = zz - MZ
            taglia(cilindro((GIU, y, z(l)), (GIU + 30, y, z(l)), 15, 40, 0.1))
            f = M.femmina(qvs["diametro_filetto"] / 2 + 0.1, qvs["passo_filetto"], -qvs["lunghezza"] - 4, -2, -qvs["lunghezza"] + M.FASE)
            SO.lungo_verso(f, (GIU + 5.2, y, z(l)), (1, 0, 0))
            taglia(f, nudo)
        # appoggio della staffa: piano largo
        taglia(estruso("piano", rettangolo(GIU, GIU + 40, -382, -254), *sorted((z(lato - 116), z(lato + 60))), 0))
        # viti della barra, da sopra, sul loro piano
        xa, ya = barra["asse"]
        taglia(estruso("piano", rettangolo(SU - 60, SU, ya - 64, ya + 64), *sorted((z(barra["gommini"] - 24), z(barra["gommini"] + 24))), 0))
        for y in (ya - M.quote("barra_ant")["interasse_viti"] / 2, ya + M.quote("barra_ant")["interasse_viti"] / 2):
            f = M.femmina(qvb["diametro_filetto"] / 2 + 0.1, qvb["passo_filetto"], -qvb["lunghezza"] - 4, 2, -qvb["lunghezza"] + M.FASE)
            SO.lungo_verso(f, (SU - 2.6, y, z(barra["gommini"])), (-1, 0, 0))
            taglia(f, nudo)
        # corno e orecchio: fori verso la scocca
        xc, yc, zc = SO.POSTI["corno_telaietto"]
        taglia(cilindro((xc, yc, z(zc - MZ)), (xc - 40, yc, z(zc - MZ)), 60, 48, 0.1), nudo)
        taglia(cilindro((xc - 5, yc, z(zc - MZ)), (xc + 60, yc, z(zc - MZ)), 7.2, 36, 0.1), nudo)
        for y in (132, 156):
            taglia(cilindro((-30, y, z(380)), (-30, y, z(450)), 5.5, 32, 0.1), nudo)
        for y, l, r in ((-122, 292, 7), (-268, 244, 8), (-60, 285, 7), (-428, 250, 6), (-430, 120, 6), (70, 330, 6), (-150, 60, 6)):
            taglia(cilindro((-80, y, z(l)), (90, y, z(l)), r, 32, 0.1), nudo)
    taglia(cilindro((-80, -32, MZ), (90, -32, MZ), 12, 48, 0.1), nudo)
    chiudi(ogg)
    accorpa(ogg)
    ogg.name = ID
    rifinisci(ogg, 32)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
