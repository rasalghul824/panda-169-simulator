"""Bocche di lamiera che reggono il tubo freno: una C aperta da una parte, dove il gommino o il capo entrano di lato."""
from mathutils import Matrix, Vector
from shapely.geometry import Point, box
from shapely.ops import unary_union

import freno_ant as F
from comune import estruso, posa, sottrai


def bocca(centro, verso, raggio, mezza, coda):
    """Piatto con la bocca attorno a `centro` (mm, sistema del disco), di traverso a `verso`. coda = quanto e' lungo dalla parte chiusa.

    Restituisce l'oggetto e il versore verso cui e' aperta.
    """
    centro, verso, fuori = Vector(centro), Vector(verso).normalized(), Vector(F.POSTI["tubo"]["fuori"])
    fuori = (fuori - verso * fuori.dot(verso)).normalized()
    r = Matrix((fuori, verso.cross(fuori), verso)).transposed()
    area = unary_union([Point(0, 0).buffer(raggio + 7, 32), box(-coda, -raggio - 2, 0, raggio + 2)])
    piatto = estruso("staffa", list(area.exterior.coords)[:-1], -mezza, mezza, 0.3)
    sottrai(piatto, estruso("bocca", list(Point(0, 0).buffer(raggio, 32).union(box(0, -raggio, 60, raggio)).exterior.coords)[:-1], -9, 9))
    return posa(piatto, centro, r.to_quaternion()), fuori


def gommino():
    t = F.POSTI["tubo"]
    return t["gommino"], t["verso_gommino"], 10.3, 1.7


def capo():
    """La gola della femmina, in fondo al tubo."""
    t = F.POSTI["tubo"]
    return Vector(t["capo"]) - Vector(t["verso_capo"]) * 4.85, t["verso_capo"], 7.25, 0.95
