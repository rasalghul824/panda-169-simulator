"""Pezzi che attraversano l'auto (sterzo, impianto freni): nascono gia' in sede.

Qui si scrive nelle coordinate del gioco, in mm: x = basso, y = verso la ruota destra, z = indietro.
Origine: asse ruota anteriore destra, faccia interna del disco, auto sollevata. I punti stanno in game/dati/impianto.json.
"""
import json
import math

from comune import DATI, chiudi, cilindro, estruso, fondi, materiale, posa, rifinisci, sottrai, tornito, unisci, vesti
from minuteria import tubo3d
from mathutils import Matrix, Vector

PUNTI = json.loads((DATI.parent / "impianto.json").read_text(encoding="utf-8"))
ALLUMINIO = ((0.55, 0.56, 0.57), 1.0, 0.45)
NERO = ((0.025, 0.025, 0.027), 0.0, 0.5)
PLASTICA = ((0.03, 0.03, 0.033), 0.0, 0.6)
ACCIAIO = ((0.45, 0.45, 0.46), 1.0, 0.35)
GOMMA = ((0.022, 0.022, 0.024), 0.0, 0.75)


def b(p):
    """Dal gioco a Blender: Z di Blender = ruota, Y = avanti."""
    return Vector((p[0], -p[2], p[1]))


def punto(nome):
    return Vector(PUNTI[nome])


def lungo(p, verso, d):
    return Vector(p) + Vector(verso).normalized() * d


def asta(p0, p1, r, lati=48, smusso=0.5):
    return cilindro(b(p0), b(p1), r, lati, smusso)


def giro(profilo, p, verso, lati=48):
    """Solido di rivoluzione (r, z) con l'asse z lungo `verso` a partire da p."""
    return posa(tornito("giro", profilo, lati), b(p), b(Vector(verso).normalized()).to_track_quat("Z", "Y"))


def piastra(contorno, p, x, y, spessore, smusso=0.4):
    """Lastra: contorno (u, v) sugli assi x, y dal punto p, spessa lungo x X y a partire da p."""
    x, y = Vector(x).normalized(), Vector(y).normalized()
    z = x.cross(y)
    o = estruso("piastra", list(contorno), 0, spessore, smusso)
    m = Matrix([[*c] for c in (b(x), b(y), b(z))]).transposed()
    return posa(o, b(p), m.to_quaternion())


def blocco(c, mezzi, smusso=1.0):
    """Parallelepipedo allineato agli assi: centro e semilati (x, y, z)."""
    a, h, k = mezzi
    return piastra([(-a, -h), (a, -h), (a, h), (-a, h)], (c[0], c[1], c[2] - k), (1, 0, 0), (0, 1, 0), 2 * k, smusso)


def tubo(punti, r, lati=16):
    return tubo3d("tubo", [b(p) for p in punti], r, lati)


def somma(pezzi):
    for p in pezzi[1:]:
        fondi(pezzi[0], p)
    return pezzi[0]


def meno(ogg, utensili):
    for u in utensili:
        sottrai(ogg, u)
    return ogg


def finito(nome, pezzi, angolo=35):
    """[(oggetto, nome del materiale, (colore, metallo, ruvidita'))] -> un pezzo solo, ogni materiale un solido chiuso."""
    for o, n, c in pezzi:
        vesti(o, c if hasattr(c, "node_tree") else materiale(n, *c))
        chiudi(o)
    ogg = unisci([o for o, _, _ in pezzi], nome)
    rifinisci(ogg, angolo)
    return ogg


def morbida(punti, raggio=25.0, passo=6.0):
    """Spezzata con gli angoli raccordati, come un tubo piegato in macchina."""
    p = [Vector(q) for q in punti]
    out = [p[0]]
    for a, c, d in zip(p, p[1:], p[2:]):
        u, v = (a - c).normalized(), (d - c).normalized()
        mezzo = max(math.acos(max(-1, min(1, u.dot(v)))) / 2, 0.05)
        if mezzo > math.pi / 2 - 0.02:
            out.append(c)
            continue
        t = min(raggio / math.tan(mezzo), (a - c).length * 0.49, (d - c).length * 0.49)
        r = t * math.tan(mezzo)
        centro = c + (u + v).normalized() * r / math.sin(mezzo)
        i, f = c + u * t - centro, c + v * t - centro
        n = max(3, int((math.pi - 2 * mezzo) * r / passo) + 2)
        for k in range(n + 1):
            out.append(centro + i.slerp(f, k / n).normalized() * r)
    out.append(p[-1])
    fitta = [out[0]]
    for q in out[1:]:
        if (q - fitta[-1]).length > 0.2:
            fitta.append(q)
    return fitta


def bocchettone(d, n):
    """Profilo (r, z) di un bocchettone per manicotto: diametro d, lungo n, col bordino che trattiene la fascetta."""
    r = d / 2
    return [(0, 0), (r, 0), (r, n - 8), (r + BORDINO, n - 7), (r + BORDINO, n - 4.5), (r - 0.8, n), (0, n)]


BORDINO = 1.2


def lunghezza(punti):
    return sum((Vector(q) - Vector(p)).length for p, q in zip(punti, punti[1:]))


# --- Tubi rigidi dei freni ---------------------------------------------------------------------------------------------
DENTRO = 9.1  # quanto il raccordo entra nella femmina M10x1


def dado_tubo(p, verso):
    """Raccordo M10x1 avvitato in una femmina la cui bocca e' in p; `verso` = dove prosegue il tubo. Restituisce il dado."""
    from raccordo_tubo_freno_ant import ID as RACCORDO
    from tubo_freno_ant import esagono, filettato
    from minuteria import quote
    q = quote(RACCORDO)
    r, rt, n = q["diametro_filetto"] / 2, q["diametro_tubo_rigido"] / 2, q["lunghezza"]
    o = tornito("raccordo", [(rt + 0.1, 1.2), (3.4, 0), *filettato(r, q["passo_filetto"], 8, 0.2), (r - 0.7, 8.8), (r - 0.7, 11), (5.2, 11), (5.2, n - 0.5), (4.8, n), (rt + 0.1, n)], 48)
    e = esagono(q["chiave"], 10, n - 0.6)
    sottrai(e, cilindro((0, 0, 5), (0, 0, n + 5), rt + 0.6, 48))
    fondi(o, e)
    return posa(o, b(lungo(p, verso, -DENTRO)), b(Vector(verso).normalized()).to_track_quat("Z", "Y"))


def bocca(p, verso, profonda=14.0):
    """Utensile per la femmina M10x1 che riceve dado_tubo(p, verso)."""
    from minuteria import femmina
    o = femmina(5.0, 1.0, -4, DENTRO + 3, 0.2)
    fondi(o, tornito("fondo", [(0, -profonda + DENTRO), (1.5, -profonda + DENTRO), (1.5, -2), (0, -2)], 48))
    return posa(o, b(lungo(p, verso, -DENTRO)), b(Vector(verso).normalized()).to_track_quat("Z", "Y"))


def inizio(p, verso, d=0.2):
    """Punto della linea d'asse di un tubo che esce da dado_tubo."""
    return lungo(p, verso, d - DENTRO)
