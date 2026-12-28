"""Motorino del freno di stazionamento: scatola degli ingranaggi dietro la pinza, motore accanto al cilindro, spina in alto. Nel sistema della pinza. Forma da foto."""
import sys
from pathlib import Path

from shapely.geometry import Point, box

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import freno_post as R  # noqa: E402
import minuteria as M  # noqa: E402
from comune import chiudi, cilindro, estruso, fondi, materiale, posa, rettangolo, rifinisci, sottrai, tornito, unisci, vesti  # noqa: E402
from pinza_freno_post import VITI_MOTORINO  # noqa: E402

ID = "motorino_freno_post"


def lastra(area, z0, z1, smusso=0.0):
    return estruso("lastra", list(area.simplify(0.04).exterior.coords)[:-1], z0, z1, smusso)


def crea(variante="nuovo"):
    q = M.quote(ID)
    z1 = -M.quote("pinza_freno_post")["lunghezza_corpo"] - 0.3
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
    viti = []
    for x, y in VITI_MOTORINO:
        fondi(corpo, lastra(Point(x, y).buffer(7.0, 32).union(Point(x * 0.6, y * 0.6).buffer(8, 32)).convex_hull, z1 - 6, z1, 0.6))
        sottrai(corpo, cilindro((x, y, z0 - 5), (x, y, z1 - 6), 6.6, 40, 0.1))
        sottrai(corpo, cilindro((x, y, z1 - 9), (x, y, z1 + 3), 2.9, 32, 0.1))
        v = tornito("vite", [(0, z1 + 9), (2.4, z1 + 9), (2.4, z1 - 6.05), (4.9, z1 - 6.05), (4.9, z1 - 9.4), (4.3, z1 - 10), (0, z1 - 10)], 40)
        sottrai(posa(v, (x, y, 0)), posa(estruso("impronta", [(2.5 * c, 2.5 * s) for c, s in ((1, 0), (0.42, 0.3), (0.5, 0.866), (0, 0.5), (-0.5, 0.866), (-0.42, 0.3), (-1, 0), (-0.42, -0.3), (-0.5, -0.866), (0, -0.5), (0.5, -0.866), (0.42, -0.3))], z1 - 13, z1 - 7.6), (x, y, 0)))
        viti.append(v)
    contatti = [estruso("contatto", rettangolo(xm + 31, xm + 38, ym + s - 0.9, ym + s + 0.9), z0 + 19.1, z0 + 19.9) for s in (-2.6, 2.6)]
    vecchio = variante != "nuovo"
    vesti(corpo, materiale("plastica", (0.12, 0.11, 0.10) if vecchio else (0.03, 0.03, 0.032), 0, 0.7 if vecchio else 0.45))
    zinco, rame = materiale("zinco", *(M.ZINCO if not vecchio else ((0.35, 0.24, 0.16), 0.3, 0.8))), materiale("contatti", (0.75, 0.70, 0.55), 1.0, 0.3)
    for o in viti:
        vesti(o, zinco)
    for o in contatti:
        vesti(o, rame)
    pezzi = [corpo, *viti, *contatti]
    for o in pezzi:
        chiudi(o)
    ogg = unisci(pezzi, ID)
    rifinisci(ogg, 35)
    return ogg


def tornito_in(x, y, profilo):
    return posa(tornito("motore", profilo, 64), (x, y, 0))


if __name__ == "__main__":
    M.genera(ID, crea)
