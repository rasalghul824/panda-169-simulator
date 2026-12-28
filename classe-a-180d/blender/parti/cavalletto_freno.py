"""Cavalletto da officina: regge il montante e la pinza appesa. Non e' un pezzo dell'auto. Sistema del disco: -X = alto."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import freno_ant as F  # noqa: E402
import minuteria as M  # noqa: E402
import montante_ant as MO  # noqa: E402
from comune import chiudi, cilindro, estruso, fondi, materiale, posa, rettangolo, rifinisci, sottrai, unisci, vesti  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from shapely.geometry import Point, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ID = "cavalletto_freno"


def scatola(x0, x1, y0, y1, z0, z1, smusso=2.0):
    return estruso("scatola", rettangolo(x0, x1, y0, y1), z0, z1, smusso)


def crea(variante="nuova"):
    q = M.quote(ID)
    terra, zm, dietro = q["altezza_asse"], MO.MORSETTO[0], -175.0
    alto = F.POSTI["gancio"][0] - 67.0
    # Il basamento resta a terra, la colonna scorre nel suo manicotto: cosi' la ruota si alza e si abbassa. Libero sotto la gomma.
    base = scatola(terra - 42, terra, -256, 256, dietro - 26, dietro + 26)
    for y in (-1, 1):
        fondi(base, scatola(terra - 42.5, terra - 0.5, *sorted((y * 206, y * 255)), dietro - 200, 60))
    fondi(base, scatola(terra - 150, terra - 10, -36, 36, dietro - 36, dietro + 36))
    sottrai(base, scatola(terra - 170, terra - 6, -28.5, 28.5, dietro - 28.5, dietro + 28.5, 0.5))
    vesti(base, materiale("base", (0.03, 0.16, 0.42), 0.0, 0.4))
    corpo = scatola(alto, terra - 10, -28, 28, dietro - 28, dietro + 28)
    # Il braccio entra nel cerchio da dietro: niente passa dove gira la gomma.
    cima = MO.MORSETTO[1] - 28
    fondi(corpo, scatola(cima, cima + 24, -20, 20, dietro, zm + 22))
    fondi(corpo, cilindro((cima + 1, 0, zm), (MO.MORSETTO[2] - 6, 0, zm), q["diametro_canna"] / 2, 64, 1))
    xs, zs = MO.SFERA  # spina sotto la sfera
    fondi(corpo, scatola(xs + 26, xs + 60, -18, 18, dietro, zs + 18))
    fondi(corpo, cilindro((xs - 12, 0, zs), (xs + 34, 0, zs), 9.9, 40, 1))
    staffe_tubo(corpo, cima)
    vesti(corpo, materiale("vernice", (0.03, 0.16, 0.42), 0.0, 0.4))
    # tondino col gancio per la pinza
    gx, gy, gz = F.POSTI["gancio"]
    punti = [(alto + 18, 15, dietro + 12), (alto + 18, gy - 60, dietro + 12), (alto + 18, gy - 25, dietro + 16), (alto + 18, gy - 7, dietro + 32), (alto + 18, gy, dietro + 58), (alto + 18, gy, gz - 24),
             (alto + 20, gy, gz - 11), (alto + 27, gy, gz - 3), (alto + 36, gy, gz), (gx - 14, gy, gz), (gx + 2, gy, gz)]
    gancio = M.tubo3d("gancio", punti + curva_gancio(gx, gy, gz), 2.6, 16)
    vesti(gancio, materiale("acciaio", (0.6, 0.6, 0.6), 1.0, 0.35))
    for o in (corpo, base, gancio):
        chiudi(o)
    ogg = unisci([corpo, base, gancio], ID)
    rifinisci(ogg, 35)
    return ogg


def staffe_tubo(corpo, cima):
    """Due staffe aperte dalla stessa parte: una stringe il gommino a meta' tubo, l'altra regge il capo dove comincia il tubo rigido."""
    t, q = F.POSTI["tubo"], M.quote("tubo_freno_ant")
    capo = Vector(t["capo"]) - Vector(t["verso_capo"]) * 4.85  # la gola della femmina
    for centro, verso, bocca, mezzo, da in ((Vector(t["gommino"]), Vector(t["verso_gommino"]), 10.3, 1.7, Vector((cima + 12, 12, -168))),
                                            (capo, Vector(t["verso_capo"]), 7.25, 0.95, Vector((t["capo"][0], 16, -190)))):
        verso.normalize()
        fuori = Vector(t["fuori"])
        fuori = (fuori - verso * fuori.dot(verso)).normalized()
        r = Matrix((fuori, verso.cross(fuori), verso)).transposed()
        piatto = estruso("staffa", list(unary_union([Point(0, 0).buffer(bocca + 7, 32), box(-bocca - 16, -bocca - 2, 0, bocca + 2)]).exterior.coords)[:-1], -mezzo, mezzo, 0.3)
        sottrai(piatto, estruso("bocca", list(Point(0, 0).buffer(bocca, 32).union(box(0, -bocca, 60, bocca)).exterior.coords)[:-1], -9, 9))
        posa(piatto, centro, r.to_quaternion())
        fondi(piatto, cilindro(centro - fuori * (bocca + 11), da, 6.0, 32, 0.5))
        fondi(corpo, piatto)


def curva_gancio(x, y, z):
    """Uncino: gira verso l'interno dell'auto e risale."""
    return [(x + 7, y, z + 1), (x + 9.5, y, z + 4), (x + 10, y, z + 8), (x + 10, y, z + 16), (x + 10, y, z + 26)]


if __name__ == "__main__":
    M.genera(ID, crea)
