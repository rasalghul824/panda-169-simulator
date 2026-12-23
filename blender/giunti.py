"""Forcelle e crociere dei giunti cardanici."""
import math

from auto import asta, giro, meno, piastra, somma
from mathutils import Vector

LARGA = 17.0  # semilarghezza della forcella


def forcella(q, centro, verso, perno, fine, raggio):
    """Due orecchie attorno al centro e un manicotto pieno che si allontana lungo `verso` fino a `fine`."""
    d, p = Vector(verso).normalized(), Vector(perno).normalized()
    a, r = q["apertura_forcella"] / 2, 9.0
    k = d.cross(p)
    sagoma = [(22, -r), (22, r)] + [(-r * math.sin(t), r * math.cos(t)) for t in (math.pi * i / 16 for i in range(17))]
    orecchie = [piastra(sagoma, Vector(centro) + p * s, d, k, LARGA - a, 0.8) for s in (LARGA, -a)]
    corpo = giro([(0, 18.5), (14, 18.5), (LARGA + 1.5, 20), (LARGA + 1.5, 23), (raggio, 28), (raggio, fine - 0.6), (raggio - 0.6, fine), (0, fine)], centro, d, 48)
    o = somma([corpo] + orecchie)
    return meno(o, [asta(Vector(centro) - p * 40, Vector(centro) + p * 40, q["diametro_crociera"] / 2 + 0.05, 32, 0.1)])


def crociera(q, centro, p1, p2):
    c, r = Vector(centro), q["diametro_crociera"] / 2
    n = LARGA - 0.1
    o = giro([(0, -8), (6, -7), (8, -3), (8, 3), (6, 7), (0, 8)], c, Vector(p1).cross(Vector(p2)), 32)
    return somma([o] + [asta(c - Vector(p) * n, c + Vector(p) * n, r, 32, 0.5) for p in (p1, p2)])
