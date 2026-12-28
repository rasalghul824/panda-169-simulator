"""Freno posteriore destro: posizioni (game/dati/freno_post.json) e sagome piane comuni a pastiglie, supporto, pinza e prove.

Sistema del disco, in mm. ATTENZIONE, non e' quello del davanti: +X = ALTO, +Y = INDIETRO (dall'asse ruota verso la pinza), +Z verso la ruota; z=0 faccia interna del disco nuovo.
Cosi' la pinza sta a +Y come davanti, e il gioco gira tutto di mezzo giro.
"""
import json
import math

from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

from freno_ant import QUI, _cima, _specchia, anello, quote, solido  # noqa: F401  (stesse funzioni, altri numeri)

POSTI = json.loads((QUI / "game/dati/freno_post.json").read_text(encoding="utf-8"))
ALA = (100.0, 114.0)      # da y a y
TRAVERSA = (83.5, 91.5)   # raggi della traversa di fuori: passa tra la campana del disco e la pastiglia


def _fondo(r, x1, passi=12):
    """Bordo basso: segue il disco, concavo. Da x1 a 0."""
    return [(x1 * (1 - i / passi), math.sqrt(r * r - (x1 * (1 - i / passi)) ** 2)) for i in range(passi + 1)]


def piastra():
    q = quote("pastiglia_freno_post")
    re, m = q["raggio_esterno"], q["larghezza"] / 2
    x = 34.0
    y0 = re - q["altezza"]
    p = _specchia(_cima(re, 41.0) + [(43.6, 121.0), (44.0, ALA[1]), (m, ALA[1]), (m, ALA[0]), (44.0, ALA[0]), (42.5, 95.0)] + _fondo(math.hypot(x, y0), x))
    return p.buffer(-0.8, 8).buffer(1.6, 8).buffer(-0.8, 8).union(box(-x, y0, -x + 3, y0 + 4)).union(box(x - 3, y0, x, y0 + 4))


def attrito():
    return _specchia(_cima(136.0, 39.0) + [(40.8, 118.0), (40.4, 100.0), (37.0, 94.0)] + _fondo(97.5, 33.0)).buffer(-1.5, 8).buffer(1.5, 8)


def posto_ala(lato, gioco=0.0):
    a, b = sorted((lato * 42.5, lato * (55.2 - gioco)))
    return box(a, ALA[0] - 1.0 + gioco, b, ALA[1] + 1.0 - gioco)


def supporto():
    """dentro: dalla parte dell'auto, coi fori delle viti. fuori: oltre il disco, due torri e la traversa. ponti: attaccano le torri ai tubi dei perni."""
    pastiglia = piastra().buffer(1.6)
    xp, yp = POSTI["perni"]
    xv, yv = POSTI["viti_supporto"]
    out = {"dentro": [box(-xv, 57, xv, 75)], "torri": [], "ponti": []}
    for s in (-1, 1):
        def p(*punti):
            return Polygon([(s * x, y) for x, y in punti])
        torre = p((44, 88), (60, 86), (69, 96), (72, 112), (68, 122), (46, 122))
        out["dentro"] += [torre, Point(s * xv, yv).buffer(15, 48), p((38, 57), (62, 58), (70, 72), (71, 100), (46, 100), (40, 78))]
        out["ponti"].append(p((54, 114), (71, 104), (xp + 10.2, yp - 2), (xp + 6, yp + 8), (xp - 8, yp + 6), (xp - 10.2, yp - 2)).union(Point(s * xp, yp).buffer(10.2, 48)))
        out["torri"].append(torre.union(p((46, 74), (58, 66), (69, 80), (71, 100), (46, 100))).difference(Point(0, 0).buffer(TRAVERSA[0], 180)))
    arco = anello(*TRAVERSA).intersection(Polygon([(0, 0), (-200, 260), (200, 260)])).union(anello(*TRAVERSA).intersection(box(-60, 55, 60, 120)))
    ali = [posto_ala(s) for s in (-1, 1)]
    out["dentro"] = unary_union(out["dentro"]).difference(pastiglia).difference(unary_union([a.buffer(-0.8) for a in ali]))
    out["traversa"] = arco
    out["torri"] = [t.difference(pastiglia).difference(a.buffer(-0.8)) for t, a in zip(out["torri"], ali)]
    return out


def angoli_viti_mozzo():
    a = quote("mozzo_post")["angolo_viti"]
    return [a, 180 - a, 180 + a, -a]


def giro(raggio, gradi):
    a = math.radians(gradi)
    return raggio * math.cos(a), raggio * math.sin(a)


def scatola_motorino(rientro=0.0):
    """Sagoma della scatola degli ingranaggi, nel sistema della pinza."""
    q = quote("motorino_freno_post")
    x, y = POSTI["motorino"][0], POSTI["motorino"][1] - POSTI["pistone"][0]
    r, p = q["raggio_grande"] - rientro, q["raggio_piccolo"] - rientro
    return unary_union([Point(0, 0).buffer(r, 64), Point(x, y).buffer(p, 48), unary_union([Point(0, 0).buffer(r - 9, 48), Point(x, y).buffer(p - 3, 48)]).convex_hull]).buffer(4, 16).buffer(-4, 16)
