"""Snodi a sfera dei cavi: sfera col gambo sulla leva, terminale di plastica a scatto sul cavo."""
import math

from auto import b, giro, meno, piastra, somma  # noqa: F401
from comune import posa, sottrai, tornito
from mathutils import Vector
from minuteria import sfera


def palla(c, r, lati=48):
    """Sfera chiusa di centro c."""
    return posa(tornito("palla", sfera(r, 84, 14) + [(0, r * math.sin(math.radians(84)))], lati), b(c))


def sfera_con_gambo(c, su, r, sotto, r_gambo=None):
    """Sfera di centro c su un gambo che scende di `sotto` mm; `su` = dal gambo verso la sfera."""
    g = r_gambo or r * 0.55
    fino = math.degrees(math.asin(g / r))
    profilo = [(0, -sotto), (g, -sotto)] + [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in [fino - 90 + (174 - fino) * k / 16 for k in range(17)]] + [(0, r * math.sin(math.radians(84)))]
    return giro(profilo, c, su, 48)


def terminale(c, su, verso, r, collo=12.0, rotto=False):
    """Guscio che scatta sulla sfera (centro c, raggio r). `su` = parte chiusa, opposta al gambo; `verso` = dove va il cavo."""
    su, verso = Vector(su).normalized(), Vector(verso).normalized()
    t = r + 2.6
    # Tornito attorno a `su`: aperto sotto, dove passa il gambo inclinato.
    sotto = -0.22 * r
    n = 14
    a0 = math.asin(sotto / t)
    fuori = [(t * math.cos(a), t * math.sin(a)) for a in [a0 + (math.pi / 2 - a0) * k / n for k in range(n)]] + [(0, t)]
    ri = r + 0.08
    b0 = math.asin(sotto / ri)
    dentro = [(0, ri)] + [(ri * math.cos(a), ri * math.sin(a)) for a in [math.pi / 2 - (math.pi / 2 - b0) * k / n for k in range(1, n + 1)]]
    o = giro(fuori + dentro, c, su, 48)
    stelo = giro([(0, r + 1.2), (4.6, r + 1.2), (4.6, r + collo - 0.6), (4.0, r + collo), (0, r + collo)], c, verso, 32)
    # Il collo non deve entrare nella sede della sfera.
    sottrai(stelo, palla(c, r + 0.9))
    from comune import fondi
    fondi(o, stelo)
    if rotto:   # guscio spaccato: la sfera esce da sola
        x = su.cross(verso)
        sottrai(o, piastra([(-1.4, -2 * r), (1.4, -2 * r), (1.4, 2 * r), (-1.4, 2 * r)], Vector(c) - verso * (3 * r), x, su, 3 * r, 0))
    return o
