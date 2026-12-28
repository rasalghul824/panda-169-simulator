"""Freno anteriore destro: posizioni (game/dati/freno_ant.json) e sagome piane comuni a pastiglie, supporto, pinza e prove.

Sistema del disco, in mm: z=0 faccia interna del disco nuovo, +Z verso la ruota, +Y dall'asse ruota verso la pinza.
"""
import json
import math
from pathlib import Path

from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

QUI = Path(__file__).resolve().parent.parent
POSTI = json.loads((QUI / "game/dati/freno_ant.json").read_text(encoding="utf-8"))


def quote(id_parte):
    d = json.loads((QUI / "game/dati/parti" / f"{id_parte}.json").read_text(encoding="utf-8"))
    return {k: v["valore"] for k, v in d["quote"].items()}


def anello(r0, r1):
    return Point(0, 0).buffer(r1, 180).difference(Point(0, 0).buffer(r0, 180))


def _specchia(meta):
    return Polygon(meta + [(-x, y) for x, y in reversed(meta) if x > 0])


def _cima(r, x1, passi=16):
    return [(x1 * i / passi, math.sqrt(r * r - (x1 * i / passi) ** 2)) for i in range(passi + 1)]


ALA = (113.0, 131.0)  # da y a y


def piastra(id_parte):
    """Contorno della piastra d'acciaio attorno all'asse ruota."""
    q = quote(id_parte)
    re, m = q["raggio_esterno"], q["larghezza"] / 2
    basso = [(56.5, ALA[0]), (54.0, 104.0), (46.0, 97.5), (30.0, 91.5)]
    y0 = re - q["altezza"]
    basso += [(15.0, y0 + 0.7), (0.0, y0)] if y0 > 85 else [(27.0, y0 + 2.5), (24.0, y0), (0.0, y0)]
    p = _specchia(_cima(re, 52.0) + [(55.5, 138.0), (56.5, ALA[1]), (m, ALA[1]), (m, ALA[0])] + basso)
    return p.buffer(-0.8, 8).buffer(1.6, 8).buffer(-0.8, 8)


def attrito():
    r = 150.5
    return _specchia(_cima(r, 52.0) + [(53.0, 108.0), (44.0, 100.5), (28.0, 96.0), (0.0, 94.5)]).buffer(-1.5, 8).buffer(1.5, 8)


def posto_ala(lato, gioco=0.0):
    """Sede dell'ala nel supporto. gioco stringe verso l'interno: il posto della molletta."""
    a, b = sorted((lato * 55.0, lato * (68.4 - gioco)))
    return box(a, ALA[0] - 1.0 + gioco, b, ALA[1] + 1.0 - gioco)


def supporto(q):
    """Sagome piane del supporto: attacco e torri dentro, ponti sopra il disco, torri fuori."""
    interna, esterna = piastra("pastiglia_int_ant").buffer(1.6), piastra("pastiglia_est_ant").buffer(1.6)
    xp, yp = POSTI["perni"]
    xv, yv = POSTI["viti_supporto"]
    libero = quote("disco_freno_ant")["diametro_esterno"] / 2 + 0.8
    out = {"dentro": [], "ponti": [], "fuori": []}
    traversa = box(-xv, 60, xv, 77)
    for s in (-1, 1):
        def p(punti):
            return Polygon([(s * x, y) for x, y in punti])
        torre = p([(58, 97), (74, 99), (83, 108), (85, 122), (80, 137), (60, 143)])
        giu = unary_union([Point(s * xv, yv).buffer(15, 48), p([(46, 62), (72, 61), (81, 74), (83, 108), (58, 108), (50, 92), (40, 77)])])
        out["dentro"].append(unary_union([torre, giu]))
        out["ponti"].append(unary_union([Point(s * xp, yp).buffer(11, 48), p([(60, 138), (60, 164), (74, 156), (98, 146), (98, 130), (84, 122)])]).intersection(anello(libero, 178.5)))
        out["fuori"].append(torre.difference(esterna).difference(posto_ala(s, 0.8)))
    out["dentro"] = unary_union([traversa, *out["dentro"]]).difference(interna).difference(posto_ala(-1, 0.8)).difference(posto_ala(1, 0.8))
    return out


def terna_sensore():
    """Assi del sensore giri nel sistema del disco: X = verso l'orecchia, Y, Z = verso fuori lungo la sonda. E l'origine, in mm."""
    r, g, z = POSTI["sensore"]
    c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
    return (s, -c, 0.0), (0.0, 0.0, -1.0), (c, s, 0.0), (r * c, r * s, z)


def sensore_in_sede():
    """La stessa cosa come matrice di Blender, in metri."""
    from mathutils import Matrix
    x, y, z, o = terna_sensore()
    return Matrix([(x[i], y[i], z[i], o[i] * 0.001) for i in range(3)] + [(0, 0, 0, 1)])


def solido(area, z0, z1, smusso=0.0, raccordo=2.5):
    """Estrude una sagoma shapely con gli angoli raccordati."""
    from comune import estruso
    area = area.buffer(-raccordo, 16).buffer(2 * raccordo, 16).buffer(-raccordo, 16)
    if area.geom_type == "MultiPolygon":
        area = max(area.geoms, key=lambda g: g.area)
    assert not area.interiors, "la sagoma non deve avere fori"
    return estruso("solido", list(area.simplify(0.04).exterior.coords)[:-1], z0, z1, smusso)
