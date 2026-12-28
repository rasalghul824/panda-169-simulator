"""Motorino del freno di stazionamento: scatola degli ingranaggi dietro la pinza, motore accanto al cilindro, spina in alto. Nel sistema della pinza. Forma da foto."""
import math
import sys
from pathlib import Path

from shapely.geometry import Point, box
from shapely.ops import unary_union

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import freno_post as R  # noqa: E402
import minuteria as M  # noqa: E402
from comune import chiudi, cilindro, estruso, fondi, materiale, posa, rettangolo, rifinisci, sottrai, tornito, unisci, vesti  # noqa: E402
from alberino_freno_post import stella  # noqa: E402
from pinza_freno_post import VITI_MOTORINO  # noqa: E402

ID = "motorino_freno_post"
ORECCHIO = M.quote(ID)["spessore_orecchie"]


def lastra(area, z0, z1, smusso=0.0):
    return estruso("lastra", list(area.simplify(0.04).exterior.coords)[:-1], z0, z1, smusso)


def crea(variante="nuovo"):
    q = M.quote(ID)
    z1 = -M.quote("pinza_freno_post")["lunghezza_corpo"] - q["gioco_appoggio"]
    z0 = z1 - q["spessore_scatola"]
    xm, ym = R.POSTI["motorino"][0], R.POSTI["motorino"][1] - R.POSTI["pistone"][0]
    rm = q["diametro_motore"] / 2
    corpo = lastra(R.scatola_motorino(1.2), z0 + 6, z1 - 3, 1.0)
    fondi(corpo, lastra(R.scatola_motorino(), z0 + 4.4, z0 + 8.2, 0.6))       # bordo del coperchio
    fondi(corpo, lastra(R.scatola_motorino(2.0), z0, z0 + 6, 1.8))            # coperchio
    fondi(corpo, lastra(R.scatola_motorino(5.0), z1 - 5, z1, 0.8))            # appoggio sulla pinza
    fondi(corpo, tornito_in(xm, ym, [(0, z1 - 5), (rm, z1 - 5), (rm, z1 + q["lunghezza_motore"] - 4), (rm - 4, z1 + q["lunghezza_motore"]), (0, z1 + q["lunghezza_motore"])]))
    for i in range(9):  # nervature sul coperchio
        x = -20 + i * 5.0
        fondi(corpo, estruso("nervo", rettangolo(x - 0.8, x + 0.8, -16, 16), z0 - 1.0, z0 + 3))
    sottrai(corpo, cilindro((0, 0, z0 - 3), (0, 0, z0 + 2), 9, 48, 0.1))
    # spina: due contatti, verso l'alto e un poco verso l'auto
    spina = box(xm + 8, ym - 7, xm + 40, ym + 7).buffer(-1.5).buffer(1.5)
    fondi(corpo, lastra(spina, z0 + 12, z0 + 27, 0.8))
    vano = estruso("vano", rettangolo(-5.6, 5.6, -5.0, 5.0), 0, 14)
    from mathutils import Matrix
    vano.data.transform(Matrix.Translation(((xm + 30) * 0.001, ym * 0.001, (z0 + 19.5) * 0.001)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    sottrai(corpo, vano)
    # orecchie delle viti: fuori dalla scatola, basse, con due nervature
    for x, y in VITI_MOTORINO:
        k = math.hypot(x, y)
        ux, uy = x / k, y / k
        orecchio = unary_union([Point(x, y).buffer(7.0, 32), Point(ux * 22, uy * 22).buffer(17, 32)]).convex_hull
        fondi(corpo, lastra(orecchio, z1 - ORECCHIO, z1, 0.6))
        for s in (-1, 1):  # nervature ai lati della testa
            cx, cy = ux * 28 - uy * 8.2 * s, uy * 28 + ux * 8.2 * s
            fondi(corpo, lastra(Point(cx, cy).buffer(3.4, 24).union(Point(cx + ux * 5, cy + uy * 5).buffer(1.0, 16)).convex_hull, z1 - 15, z1 - 1, 0.4))
        sottrai(corpo, cilindro((x, y, z0 - 5), (x, y, z1 - ORECCHIO), 5.9, 40, 0.1))
        sottrai(corpo, cilindro((x, y, z1 - ORECCHIO - 3), (x, y, z1 + 3), 3.3, 32, 0.1))
    # mozzetto che prende il codolo dell'alberino, e la tenuta attorno
    alb = M.quote("alberino_freno_post")
    sottrai(corpo, cilindro((0, 0, z1 - 14), (0, 0, z1 + 3), 11.0, 64, 0.1))
    mozzetto = tornito("mozzetto", [(0, z1 - 14.5), (10.4, z1 - 14.5), (10.4, z1 - 13.9), (8.2, z1 - 13.9), (8.2, z1 - 1.6), (7.6, z1 - 1.0), (0, z1 - 1.0)], 64)
    sottrai(mozzetto, stella(alb["diametro_codolo"] / 2 + 0.25, z1 - 11, z1 + 2))
    sottrai(corpo, tornito("gola", [(12.6, z1 - 2.4), (15.4, z1 - 2.4), (15.4, z1 + 2), (12.6, z1 + 2)], 96))
    tenuta = tornito("tenuta", [(12.65, z1 - 2.35), (15.35, z1 - 2.35), (15.35, z1 - 0.7), (14.0, z1 + 0.25), (12.65, z1 - 0.7)], 96)
    vecchio, bloccato = variante != "nuovo", variante == "bloccato"
    contatti = [estruso("contatto", rettangolo(xm + 31, xm + 38, ym + s - 0.9, ym + s + 0.9), z0 + 19.1, z0 + 19.9) for s in (-2.6, 2.6)]
    vesti(corpo, materiale("plastica", (0.12, 0.11, 0.10) if vecchio else (0.03, 0.03, 0.032), 0, 0.7 if vecchio else 0.45))
    zinco, rame = materiale("zinco", *(M.ZINCO if not vecchio else ((0.35, 0.24, 0.16), 0.3, 0.8))), materiale("contatti", (0.75, 0.70, 0.55), 1.0, 0.3)
    vesti(mozzetto, zinco)
    vesti(tenuta, materiale("gomma", (0.018, 0.018, 0.018), 0.0, 0.75 if vecchio else 0.55))
    for o in contatti:
        vesti(o, rame)
    pezzi = [corpo, mozzetto, tenuta, *contatti]
    if bloccato:  # acqua nella spina: ossido verde sui contatti
        verde = materiale("ossido", (0.25, 0.55, 0.42), 0.0, 0.95)
        for s, a, b in ((-2.6, 31.5, 35.2), (2.6, 32.6, 37.0), (0.6, 24.0, 25.6)):
            o = lastra(Point(xm + a, ym + s).buffer(1.5, 12).union(Point(xm + b, ym + s * 0.9).buffer(1.1, 12)).convex_hull, z0 + 18.2, z0 + 20.6, 0.5)
            sottrai(o, estruso("contatto", rettangolo(xm + 30.98, xm + 38.02, ym + s - 0.92, ym + s + 0.92), z0 + 19.08, z0 + 19.92))
            vesti(o, verde)
            pezzi.append(o)
    for o in pezzi:
        chiudi(o)
    ogg = unisci(pezzi, ID)
    rifinisci(ogg, 35)
    return ogg


def tornito_in(x, y, profilo):
    return posa(tornito("motore", profilo, 64), (x, y, 0))


if __name__ == "__main__":
    M.genera(ID, crea)
