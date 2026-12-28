"""PROVVISORIO: un tratto inventato di braccio posteriore, con un moncone d'ammortizzatore. Regge mozzo, supporto della pinza e tubo finche' non arriva l'asse vero (passo 4).

Nel sistema del disco (blender/freno_post.py): +X alto, +Y indietro, +Z ruota.
"""
import sys
from pathlib import Path

from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import freno_post as R  # noqa: E402
import minuteria as M  # noqa: E402
from parapolvere_post import sagoma  # noqa: E402
from comune import chiudi, cilindro, come_fusione, estruso, fondi, materiale, normale_grana, posa, rettangolo, rifinisci, sottrai, tornito, unisci, uv_cubica, vesti  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

ID = "attacco_post"


def crea(variante="nuovo"):
    q = M.quote(ID)
    zm, zs, rf = q["faccia_mozzo"], q["faccia_supporto"], q["diametro_foro"] / 2
    dietro, sotto = zm - q["spessore_piastra"], zs - q["spessore_orecchie"]
    viti = [R.giro(M.quote("mozzo_post")["raggio_viti"], g) for g in R.angoli_viti_mozzo()]
    xv, yv = R.POSTI["viti_supporto"]
    piastra = unary_union([Point(0, 0).buffer(rf + 9, 64), *[Point(*v).buffer(14, 32) for v in viti]])
    corpo = estruso("piastra", list(piastra.exterior.coords)[:-1], dietro - 0.6, zm + 0.6)
    ali = unary_union([box(-xv, 50, xv, 72), *[Point(s * xv, yv).buffer(15, 32) for s in (-1, 1)], *[Polygon([(s * 40, 40), (s * 62, 30), (s * 72, 44), (s * 70, 70), (s * 40, 72)]) for s in (-1, 1)]])
    fondi(corpo, R.solido(ali, sotto - 0.6, zs + 0.6, raccordo=2))
    fondi(corpo, estruso("radice", rettangolo(-30, 30, -84, -50), -50, zm - 1, 2))
    fondi(corpo, estruso("braccio", rettangolo(-30, 30, -156, -52), -84, -26, 6))
    come_fusione(corpo, 1.2, 10, 20000)
    usato = variante == "usato"
    vernice = materiale("fusione", (0.05, 0.05, 0.052) if not usato else (0.12, 0.08, 0.06), 0.2, 0.6, normale_grana("n_fusione", 0.10, 9))
    vesti(corpo, vernice)
    lucido = materiale("lavorato", (0.45, 0.44, 0.42) if usato else (0.7, 0.7, 0.71), 1.0, 0.4)
    rosso = materiale("taglio", (0.55, 0.03, 0.02), 0.0, 0.5)

    def taglia(u, m=lucido):
        vesti(u, m)
        sottrai(corpo, u)

    taglia(cilindro((0, 0, -130), (0, 0, 40), rf, 96, 0.1))
    # faccia piana per parapolvere e mozzo: sotto l'asse tutta, sopra solo una tasca, perche' le orecchie del supporto pinza stanno piu' avanti
    tasca = unary_union([sagoma(M.quote("parapolvere_post")).buffer(2), Point(0, 0).buffer(58), *[Point(*v).buffer(14.8, 32) for v in viti], box(-200, -200, 200, 26)])
    taglia(estruso("faccia", list(Polygon(tasca.exterior).simplify(0.05).exterior.coords)[:-1], zm, zm + 60))
    taglia(estruso("piano", [(-120, 52.0), (120, 52.0), (120, 120), (-120, 120)], zs, zs + 30))
    taglia(estruso("fine", rettangolo(-60, 60, -260, -150), -140, 20), rosso)
    for x, y in viti:
        taglia(cilindro((x, y, dietro - 80), (x, y, dietro), 13.0, 48, 0.1))
        taglia(cilindro((x, y, dietro - 5), (x, y, zm + 5), 6.6, 32, 0.1))
    for s in (-1, 1):
        taglia(cilindro((s * xv, yv, sotto - 30), (s * xv, yv, sotto), 13.4, 48, 0.1))
        taglia(cilindro((s * xv, yv, sotto - 5), (s * xv, yv, zs + 5), 6.6, 32, 0.1))
    chiudi(corpo)
    uv_cubica(corpo)
    # staffa del tubo freno: una lama che tiene il capo del flessibile
    capo, v = Vector(R.POSTI["tubo"]["capo"]), Vector(R.POSTI["tubo"]["verso_capo"]).normalized()
    fianco = v.cross(Vector((1, 0, 0)))  # il piatto: x, fianco; la lama corre lungo il tubo rigido fino al braccio
    piatto = Polygon(rettangolo(-11, 11, -14, 11)).difference(Point(0, 0).buffer(7.4, 32)).difference(box(-7.4, 0, 7.4, 30))
    staffa = estruso("piatto", list(piatto.exterior.coords)[:-1], -5.75, -3.95, 0.3)
    fondi(staffa, estruso("lama", rettangolo(-11, 11, -14.5, -12), -5.75, 125, 0.3))
    staffa.data.transform(Matrix([(1, fianco[0], v[0], capo[0] * 0.001), (0, fianco[1], v[1], capo[1] * 0.001), (0, fianco[2], v[2], capo[2] * 0.001), (0, 0, 0, 1)]))
    vesti(staffa, materiale("zinco", *(M.ZINCO if not usato else ((0.35, 0.24, 0.16), 0.3, 0.8))))
    # moncone dell'ammortizzatore, con la sua barra
    y, z = R.POSTI["moncone"]
    x0 = 58.0
    moncone = tornito("moncone", [(0, 0), (20, 0), (22, 2), (22, 178), (0, 178)], 64)
    moncone.data.transform(Matrix.Translation((x0 * 0.001, y * 0.001, z * 0.001)) @ Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1))))
    fondi(moncone, cilindro((44, y - 17, z), (44, y + 17, z), 17, 48, 1))
    fondi(moncone, M.tubo3d("barra", [(16, -96, -70), (40, -102, -96), (84, -84, -124), (96, -40, -140), (88, y - 5, z)], 9.0, 20))  # gira al largo: dietro alle viti del mozzo ci passa la bussola
    vesti(moncone, materiale("vernice", (0.03, 0.03, 0.032) if not usato else (0.10, 0.07, 0.05), 0.1, 0.5))
    fine = cilindro((x0 + 178.05, y, z), (x0 + 179, y, z), 21.5, 64, 0.1)
    vesti(fine, rosso)
    for o in (staffa, moncone, fine):
        chiudi(o)
    ogg = unisci([corpo, staffa, moncone, fine], ID)
    rifinisci(ogg, 40)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
