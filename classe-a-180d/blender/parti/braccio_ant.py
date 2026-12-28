"""Braccio anteriore destro, a ruota sollevata. Assi del disco (-X = alto, +Y = avanti, +Z = ruota), zero nel centro della sfera.

Un materiale per ogni parte che nel gioco si muove da sola: il getto con gomme e tubetti gira col braccio, la staffa sta col telaietto,
il perno col montante, la cuffia a meta' strada. Forma dalle foto (docs/parti/braccio_ant.md).
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import minuteria as M  # noqa: E402
import sospensione_ant as SO  # noqa: E402
from comune import chiudi, cilindro, come_fusione, estruso, fondi, materiale, normale_grana, posa, rifinisci, sottrai, tornito, unisci, uv_cubica, vesti  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ID = "braccio_ant"
PUNTA = 70.0      # fine del filetto, lungo il perno
SOPRA = 12.0      # faccia alta della scatola della sfera, lungo il perno
_x, YB, _z = SO.POSTI["braccio"]["anteriore"]
B0 = Vector((_x - SO.SFERA[0], 0.0, _z - SO.SFERA[2]))   # asse dei silent block, dal centro della sfera
LUNGO = B0.length
YP = SO.POSTI["braccio"]["posteriore"]


def raggio_cono(q, t):
    """Raggio del cono del perno a t mm dal centro della sfera."""
    piede, _, sopra = SO.POSTI["cono_sfera"]
    a, b = q["cono_grande"] / 2, q["cono_piccolo"] / 2
    return a + (b - a) * (t - piede - 2) / (sopra - piede - 2)


def nel_disco(ogg):
    """Dal piano del braccio (X verso i silent block, Y avanti, Z in basso) agli assi del disco."""
    a = B0.normalized()
    y = Vector((0, 1, 0))
    ogg.data.transform(Matrix((a, y, a.cross(y))).transposed().to_4x4())
    return ogg


def sagoma():
    """Contorno del getto nel suo piano: un ramo dalla sfera al silent block davanti, uno curvo verso quello dietro."""
    ramo = Polygon([(-4, 25), (60, 23), (130, 26), (210, 33), (300, 38), (LUNGO + 12, 38), (LUNGO + 12, -18), (LUNGO - 40, -26), (LUNGO - 47, -70), (LUNGO - 38, -122), (LUNGO - 14, -190), (LUNGO + 14, -238), (LUNGO + 15, YP + 37),
                    (LUNGO - 15, YP + 37), (342, -232), (306, -188), (264, -142), (214, -100), (162, -64), (108, -38), (50, -27), (-4, -25)])
    return unary_union([ramo.buffer(-12).buffer(12), Point(0, 0).buffer(25, 48)]).buffer(10).buffer(-10)


def anello(r0, r1, y0, y1, lati=72):
    """Tubo lungo Y attorno all'asse dei silent block, nel piano del braccio."""
    o = tornito("anello", [(r0, y0), (r1, y0), (r1, y1), (r0, y1)] if r0 else [(0, y0), (r1, y0), (r1, y1), (0, y1)], lati)
    o.data.transform(Matrix.Rotation(-math.pi / 2, 4, "X"))
    return posa(o, (LUNGO, 0, 0))


def crepa(r, y0, y1, da, a, largo):
    """Fessura curva e irregolare nella gomma, passante."""
    n = 28
    punti = [((r + 2.2 * math.sin(k * 2.1) + 1.1 * math.sin(k * 5.3)) * math.cos(t), (r + 2.2 * math.sin(k * 2.1) + 1.1 * math.sin(k * 5.3)) * math.sin(t))
             for k, t in ((k, math.radians(da + (a - da) * k / n)) for k in range(n + 1))]
    fetta = unary_union([Point(p).buffer(largo * (0.25 + 0.75 * math.sin(math.pi * (k + 0.5) / (n + 1))), 6) for k, p in enumerate(punti)] + [LineString(punti).buffer(largo * 0.3)])
    o = estruso("crepa", list(fetta.simplify(0.05).exterior.coords)[:-1], y0 - 3, y1 + 3)
    o.data.transform(Matrix.Rotation(-math.pi / 2, 4, "X"))
    return posa(o, (LUNGO, 0, 0))


def getto(q):
    h, anima = q["spessore"] / 2, q["spessore_anima"] / 2
    area = sagoma()
    ogg = estruso("getto", list(area.simplify(0.1).exterior.coords)[:-1], -h, h, 3)
    # incavi sulle due facce: restano l'anima e i bordi
    pieni = unary_union([Point(0, 0).buffer(33), Point(284, -42).buffer(28), box(LUNGO - 45, -30, LUNGO + 40, 60), box(LUNGO - 60, YP - 30, LUNGO + 40, YP + 79)])
    fossa = area.buffer(-9).difference(pieni).buffer(-6).buffer(6)
    for f in (fossa.geoms if fossa.geom_type == "MultiPolygon" else [fossa]):
        if f.area > 300:
            c = list(f.simplify(0.1).exterior.coords)[:-1]
            sottrai(ogg, estruso("fossa", c, anima, h + 5))
            sottrai(ogg, estruso("fossa", c, -h - 5, -anima))
    ra, la = q["diametro_silent_ant"] / 2, 24.0
    fondi(ogg, anello(0, ra + 6.5, YB - la, YB + la))
    fondi(ogg, anello(0, 17.5, YP + 29, YP + 75))
    fondi(ogg, tornito("scatola", [(0, -SOPRA), (q["diametro_scatola"] / 2, -SOPRA), (q["diametro_scatola"] / 2 + 1, -SOPRA + 4), (q["diametro_scatola"] / 2 + 1, 17), (19, 20), (0, 20)], 72))
    come_fusione(ogg, 1.5, 12, 30000)
    return ogg


def crea(variante="nuovo"):
    q = M.quote(ID)
    nuovo = variante == "nuovo"
    corpo = getto(q)
    vesti(corpo, materiale("fusione", (0.62, 0.62, 0.62) if nuovo else (0.35, 0.34, 0.32), 0.8, 0.6, normale_grana("n_fusione", 0.12, 8)))
    lucido = materiale("lavorato", (0.75, 0.75, 0.76) if nuovo else (0.45, 0.44, 0.42), 1.0, 0.35)

    def taglia(u):
        vesti(u, lucido)
        sottrai(corpo, u)

    ra, la, rs = q["diametro_silent_ant"] / 2, 24.0, q["diametro_sfera"] / 2
    taglia(anello(0, ra, YB - la - 8, YB + la + 8, 96))
    for y in (YB - la, YB + la):
        s = 1 if y > YB else -1
        taglia(anello(0, ra + (15 if s > 0 else 24), *sorted((y, y + (9 if s > 0 else 22) * s)), 96))
    taglia(tornito("sede", [(0, -rs - 0.25), *[((rs + 0.25) * math.cos(math.radians(g)), (rs + 0.25) * math.sin(math.radians(g))) for g in range(-80, 90, 10)], (0, rs + 0.25)], 64))
    taglia(tornito("bocca", [(0, -SOPRA - 6), (15.5, -SOPRA - 6), (15.0, -SOPRA), (11.4, -7.4), (0, -7.4)], 64))
    taglia(estruso("foro", list(Point(284, -42).buffer(15, 40).exterior.coords)[:-1], -40, 40))
    taglia(tornito("faccia", [(0, -SOPRA - 20), (40, -SOPRA - 20), (40, -SOPRA), (0, -SOPRA)], 64))
    # il ramo dietro finisce in un perno che entra nella gomma
    lp = q["lunghezza_silent_post"] / 2
    corpo2 = anello(0, 12.0, YP - lp - 2, YP + 70)
    vesti(corpo2, lucido)
    fondi(corpo, corpo2)
    # gomme e tubetti
    rt = q["foro_silent"] / 2
    lt = q["lunghezza_silent_ant"] / 2
    gomma = anello(rt + 6.0, ra - 0.02, YB - la + 1.5, YB + la - 1.5, 96)
    rp = q["diametro_silent_post"] / 2 - 3.0
    dietro = anello(12.02, rp - 0.02, YP - lp + 4, YP + lp - 4, 96)
    for g in (90, 270):  # i vuoti che rendono morbida la gomma in un verso
        t = math.radians(g)
        sottrai(dietro, estruso_y(Polygon([(LUNGO + 22 * math.cos(t) + dx, 22 * math.sin(t) + dz) for dx, dz in ((-10, -3.5), (10, -3.5), (12, 0), (10, 3.5), (-10, 3.5), (-12, 0))]).buffer(1.5), YP - 60, YP + 60))
    if variante == "crepato":
        sottrai(dietro, crepa(25.5, YP - lp, YP + lp, -62, 60, 3.2))
        sottrai(gomma, crepa(20.0, YB - la, YB + la, 20, 120, 1.0))
    tela = materiale("gomma", (0.02, 0.02, 0.02) if nuovo else (0.07, 0.065, 0.06), 0.0, 0.8)
    for o in (gomma, dietro):
        vesti(o, tela)
    ferro = materiale("acciaio", *M.ZINCO)
    tubetto = anello(rt + 0.25, rt + 5.98, YB - lt + 0.03, YB + lt - 0.03, 64)
    rondella = anello(0, 17, YP - lp - 5.5, YP - lp - 2.02, 48)
    testa = M.esagono(17, 0, 9)
    testa.data.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
    fondi(rondella, posa(testa, (LUNGO, YP - lp - 5.0, 0)))
    for o in (tubetto, rondella):
        vesti(o, ferro)
    pezzi = [nel_disco(o) for o in (corpo, gomma, dietro, tubetto, rondella)]
    # staffa del silent block dietro: anello, spalle e piastra sotto il telaietto. Sta dritta con l'auto.
    piano = SO.POSTI["piano_telaietto"][1]
    viti = SO.POSTI["viti_staffa_braccio"]
    lastra = unary_union([Point(y, z).buffer(14, 32) for y, z in viti] + [box(YP - 30, _z - 24, YP + 30, _z + 30)]).convex_hull
    staffa = M.fascia(lastra, "x", piano + 0.02, piano + 5.2, 0.6)
    fondi(staffa, estruso_xz(Polygon([(piano + 4, _z - 33), (piano + 4, _z + 33), (_x - 6, _z + 38.0), (_x - 6, _z - 38.0)]), YP - lp, YP + lp))
    est = cilindro((_x, YP - lp, _z), (_x, YP + lp, _z), rp + 4.0, 96, 0.6)
    fondi(staffa, est)
    sottrai(staffa, cilindro((_x, YP - lp - 9, _z), (_x, YP + lp + 9, _z), rp, 96, 0.1))
    for y, z in viti:
        sottrai(staffa, cilindro((piano - 9, y, z), (piano + 20, y, z), 6.5, 32, 0.1))
    vesti(staffa, materiale("staffa", (0.7, 0.7, 0.7) if nuovo else (0.4, 0.38, 0.36), 0.9, 0.45))
    posa(staffa, (-SO.SFERA[0], 0, -SO.SFERA[2]))
    # perno con la sfera, il cono e il filetto; brugola in punta per tenerlo fermo
    r, p = q["diametro_filetto"] / 2, q["passo_filetto"]
    piede, _, sopra = SO.POSTI["cono_sfera"]
    giu = math.degrees(math.acos(7.5 / rs))
    f = M.filetto(r, p, sopra + 0.6 - p / 2, PUNTA - M.FASE + 0.2, PUNTA - M.FASE)
    perno = tornito("perno", [(0, -rs), *[(rs * math.cos(math.radians(g)), rs * math.sin(math.radians(g))) for g in range(-80, int(giu), 8)], (7.5, math.sqrt(rs * rs - 56.25)), (7.5, 15),
                              (raggio_cono(q, piede + 1), 19), (raggio_cono(q, piede), piede), (raggio_cono(q, sopra - 0.8), sopra - 0.8), (r - 0.62 * p, sopra - 0.1), *f, (r - 1.2, PUNTA), (0, PUNTA)], 48)
    e = 7 / math.sqrt(3)
    sottrai(perno, tornito("brugola", [(0, PUNTA - 7), (e, PUNTA - 7), (e, PUNTA + 3), (0, PUNTA + 3)], 6))
    vesti(perno, materiale("perno", (0.8, 0.8, 0.8) if nuovo else (0.5, 0.42, 0.32), 1.0, 0.25))
    cuffia = tornito("cuffia", [(19.5, SOPRA + 0.05), (23.5, SOPRA + 0.05), (25.2, SOPRA + 2.6), (23.8, SOPRA + 5.0), (18.0, SOPRA + 7.6), (13.5, piede - 1.5), (11.2, piede - 1.5), (11.2, piede - 3.0),
                                (17.0, SOPRA + 6.0), (22.0, SOPRA + 3.8), (23.0, SOPRA + 2.6), (22.0, SOPRA + 1.6), (19.5, SOPRA + 1.6)], 72)
    if variante == "sfera_lenta":
        n = 14
        strappo = [(8 + 20 * k / n, 1.0 + 3.6 * math.sin(math.pi * k / n) + 1.3 * math.sin(k * 2.7)) for k in range(n + 1)] + [(28 - 20 * k / n, -1.0 - 3.0 * math.sin(math.pi * k / n) + 1.2 * math.sin(k * 3.9)) for k in range(n + 1)]
        u = estruso("strappo", strappo, SOPRA - 4, piede + 4)
        u.data.transform(Matrix.Rotation(math.radians(-115), 4, "Z"))
        sottrai(cuffia, u)
    vesti(cuffia, materiale("cuffia", (0.015, 0.015, 0.015) if nuovo else (0.06, 0.055, 0.05), 0.0, 0.7))
    for o in (perno, cuffia):
        SO.lungo_verso(o, (0, 0, 0), SO.PERNO)
    tutti = [*pezzi, staffa, perno, cuffia]
    for o in tutti:
        chiudi(o)
    uv_cubica(corpo)
    ogg = unisci(tutti, ID)
    rifinisci(ogg, 38)
    return ogg


def estruso_y(area, y0, y1):
    """Sagoma (x, z) nel piano del braccio, estrusa lungo Y."""
    return M.fascia(area, "y", y0, y1)


estruso_xz = estruso_y

if __name__ == "__main__":
    M.genera(ID, crea)
