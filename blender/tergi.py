"""Tergicristallo davanti (N15) e lavavetri (N22): serbatoio, tubo, ugelli, tiranteria, bracci e spazzole. Coordinate dell'auto; scrive game/dati/tergi.json.

La tiranteria lavora in un piano parallelo al vetro in mezzeria: u verso sinistra, v su lungo il vetro, w in fuori. Origine sul bordo basso del vetro.
A riposo le spazzole sono in basso; un giro della manovella le porta su e giu'. Stessi conti di game/script/tergi.gd e tests/tergi.py, che leggono la tabella `fasi`.
"""
import json
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
import bpy  # noqa: E402,F401
from mathutils import Matrix, Vector  # noqa: E402

from auto import DATI  # noqa: E402
from elettrico import SX, SU, DIETRO, Terna, V  # noqa: E402
from minuteria import quote  # noqa: E402
from motore import verso_y  # noqa: E402
from superfici import BASE_P, CURVA, PENDE_P, z_parabrezza  # noqa: E402

M = -678.0
_n = math.hypot(PENDE_P, 1.0)
PIANO = Terna(V((-BASE_P[0], M, BASE_P[1])), SX, V((-PENDE_P / _n, 0, 1 / _n)))      # w = u x v = fuori
# (u, v, w) della testa dell'albero, di guida e del passeggero. La testa sta sotto il bordo del cofano che si apre e sopra la griglia.
PERNI = {"guida": (470.0, -19.0, -4.5), "pass": (10.0, -14.0, -4.0)}
W_LEVA = -49.5                                            # le due leve
W_ASTA = {"guida": -41.0, "pass": -32.0}                  # le due aste, una sopra l'altra, sopra la manovella
V_TUBO, W_TUBO = -20.0, -39.0
LEVA = 46.0
MANOVELLA = (240.0, -72.0)                                # u, v dell'asse del motorino
R_MANOVELLA = 32.0
W_MOTORE = -96.0                                          # asse del motorino; la manovella sta 46.5 piu' su
BRACCIO = {"guida": 432.0, "pass": 340.0}                 # dal perno al centro della spazzola
RIPOSO = {"guida": 834.0, "pass": 812.0}                  # altezza della spazzola ferma, sul vetro
CERNIERA = 44.0
FILO = 0.35                                               # aria tra gomma e vetro
FASI = 48


def lungo(quale):
    return quote(f"spazzola_tergicristallo_{quale}")["lunghezza"]


def sul_vetro(u, su):
    """Punto della faccia esterna del vetro."""
    return V((-su, M - u, z_parabrezza(su, -u)))


def locale(p):
    d = p - PIANO.o
    return d.dot(PIANO.u), d.dot(PIANO.v), d.dot(PIANO.w)


def quota(u, v):
    """w della faccia esterna del vetro davanti al punto u, v."""
    w = 0.0
    for _ in range(14):
        p = PIANO.p(u, v, w)
        w += (z_parabrezza(-p.x, p.y - M) - p.z) / (PIANO.w.z + PIANO.w.x / PENDE_P)
    return w


def centro_spazzola(quale):
    """u, v del centro della spazzola a riposo."""
    pu, pv, _ = PERNI[quale]
    u = pu - BRACCIO[quale]
    for _ in range(12):
        v = locale(sul_vetro(u, RIPOSO[quale]))[1]
        u = pu - math.sqrt(BRACCIO[quale] ** 2 - (v - pv) ** 2)
    return u, v


def filo_spazzola(quale, n=23):
    """Filo della gomma a riposo: [(u, v, w)]. Curvo la meta' del vetro: la gomma vera si piega, questa no."""
    c, _ = centro_spazzola(quale)
    h = lungo(quale) / 2
    p = [locale(sul_vetro(c - h + 2 * h * k / (n - 1), RIPOSO[quale])) for k in range(n)]
    a, b = p[0], p[-1]
    f = [(x[0], x[1], (x[2] + a[2] + (b[2] - a[2]) * k / (n - 1)) / 2) for k, x in enumerate(p)]
    sale = FILO - min(w - quota(u, v) for u, v, w in f)
    return [(u, v, w + sale) for u, v, w in f]


def _leva(quale, giro):
    """Angolo della leva (0 = verso il basso, + = verso sinistra) e punto del perno, a `giro` radianti della manovella."""
    pu, pv, _ = PERNI[quale]
    q = (MANOVELLA[0] + R_MANOVELLA * math.cos(giro), MANOVELLA[1] + R_MANOVELLA * math.sin(giro))
    c = LUNGHE[quale]
    d = math.hypot(q[0] - pu, q[1] - pv)
    # Intersezione dei due cerchi, dal lato basso.
    t = math.acos(max(-1.0, min(1.0, (LEVA ** 2 + d * d - c * c) / (2 * LEVA * d))))
    base = math.atan2(q[1] - pv, q[0] - pu)
    punti = [(pu + LEVA * math.cos(base + s * t), pv + LEVA * math.sin(base + s * t)) for s in (-1, 1)]
    p = min(punti, key=lambda x: x[1])
    return math.atan2(p[0] - pu, -(p[1] - pv)), p, q


LUNGHE = {k: math.hypot(MANOVELLA[0] - PERNI[k][0], MANOVELLA[1] + 0.0 - (PERNI[k][1] - LEVA)) for k in PERNI}
_giri = [2 * math.pi * k / 720 - math.pi for k in range(720)]
G0 = max(_giri, key=lambda g: _leva("guida", g)[0])       # punto morto: spazzole in basso


def rot(gradi, asse, perno):
    return Matrix.Translation(perno) @ Matrix.Rotation(math.radians(gradi), 4, asse) @ Matrix.Translation(-perno)


def alzata(quale, giro_leva, prima):
    """Gradi sulla cerniera a molla perche' la gomma sfiori il vetro col braccio girato di `giro_leva`."""
    pu, pv, pw = PERNI[quale]
    cu, cv = centro_spazzola(quale)
    d = Vector(((cu - pu), (cv - pv))).normalized()
    cer = PIANO.p(pu + d.x * CERNIERA, pv + d.y * CERNIERA, pw)
    asse = PIANO.verso((-d.y, d.x, 0.0))
    m = rot(giro_leva, PIANO.w, PIANO.p(pu, pv, 0))
    filo = [PIANO.p(*p) for p in filo_spazzola(quale)]

    def aria(a):
        t = m @ rot(a, asse, cer)
        out = 1e9
        for p in filo:
            u, v, w = locale(t @ p)
            out = min(out, w - quota(u, v))
        return out
    lo, hi = prima - 4.0, prima + 4.0
    segno = 1.0 if aria(hi) > aria(lo) else -1.0
    for _ in range(26):
        a = (lo + hi) / 2
        if (aria(a) > FILO) == (segno > 0):
            hi = a
        else:
            lo = a
    return (lo + hi) / 2


def cerniera(quale):
    """Punto e asse della cerniera del braccio a riposo."""
    pu, pv, pw = PERNI[quale]
    cu, cv = centro_spazzola(quale)
    d = Vector(((cu - pu), (cv - pv))).normalized()
    return PIANO.p(pu + d.x * CERNIERA, pv + d.y * CERNIERA, pw), PIANO.verso((-d.y, d.x, 0.0)), d


def fasi():
    """Per ogni passo del giro: manovella, leva e asta di guida, leva e asta del passeggero, alzate dei due bracci. Gradi."""
    zero = {k: _leva(k, G0) for k in PERNI}
    dire = lambda p, q: math.degrees(math.atan2(p[1] - q[1], p[0] - q[0]))  # noqa: E731
    out, al = [], {"guida": 0.0, "pass": 0.0}
    for i in range(FASI + 1):
        g = G0 + 2 * math.pi * i / FASI
        r = [360.0 * i / FASI]
        for k in ("guida", "pass"):
            a, p, q = _leva(k, g)
            r += [math.degrees(a - zero[k][0]), dire(p, q) - dire(zero[k][1], zero[k][2])]
        for k, j in (("guida", 1), ("pass", 3)):
            al[k] = alzata(k, r[j], al[k])
            r.append(al[k])
        out.append([round(x, 4) for x in r])
    return out


# --- Serbatoio --------------------------------------------------------------------------------------------------------
# su0, su1, y0, y1, z0, z1 del corpo dietro il faro destro; collo verticale fino al tappo.
SERBATOIO = (45.0, 160.0, -133.0, 20.0, -484.0, -366.0)
COLLO = (-120.0, -418.0)                                  # y, z
SU_TAPPO = 560.0
Y_LONGHERONE = -156.0 + 0.05
VITI_SERBATOIO = [V((-148.0, Y_LONGHERONE + 3.0 + 0.05, z)) for z in (-462.0, -352.0)]
UGELLI = (250.0, 118.0)                                   # d, z sul cofano
Y_TUBO = -86.0                                            # tra la cerniera del cofano e la griglia


def sotto_cofano(z, d):
    """Punto della pelle del cofano e sua normale."""
    from carrozzeria import cofano
    p, a, b = cofano(z, d), cofano(z + 2, d), cofano(z, d + 2)
    return p, ((b - p).cross(a - p)).normalized() * (1 if ((b - p).cross(a - p)).x < 0 else -1)


def viti_tiranteria():
    """(posizione, verso della testa): due sotto il ripiano della paratia, due tra la piastra e il motorino."""
    from cellula import RIPIANO
    s = quote("tiranteria_tergicristallo")["spessore"]
    sotto = [(V((-(RIPIANO - 0.05 - s - 0.05), M - u, 247.0)), -SU) for u in (PERNI["guida"][0] + 44.0, PERNI["pass"][0] - 44.0)]
    motore = [(PIANO.p(MANOVELLA[0] + a, MANOVELLA[1] + b, W_MOTORE + 20.05 + s + 0.05), PIANO.w) for a, b in ((-23.0, -24.0), (23.0, 24.0))]
    return sotto + motore


def dadi():
    """Dadi dei bracci: faccia d'appoggio."""
    return {k: PIANO.p(p[0], p[1], p[2] + 0.05) for k, p in PERNI.items()}


def sedi():
    zero = V((0, 0, 0))
    out = [(i, i, zero, None, False) for i in ("serbatoio_lavavetri", "tubo_lavacristallo", "tiranteria_tergicristallo", "braccio_tergicristallo_guida", "braccio_tergicristallo_pass", "spazzola_tergicristallo_guida", "spazzola_tergicristallo_pass")]
    for n, d in (("destro", UGELLI[0]), ("sinistro", -UGELLI[0])):
        p, v = sotto_cofano(UGELLI[1], d)
        out.append((f"ugello_lavacristallo {n}", "ugello_lavacristallo", p, verso_y(v), False))
    out += [(f"vite_lavavetri {k}", "vite_lavavetri", p, verso_y(V((0, 1, 0))), False) for k, p in enumerate(VITI_SERBATOIO)]
    out += [(f"vite_tergicristallo {'telaio' if k < 2 else 'motorino'} {k % 2}", "vite_tergicristallo", p, verso_y(v), False) for k, (p, v) in enumerate(viti_tiranteria())]
    out += [(f"dado_tergicristallo {k}", "dado_tergicristallo", p, verso_y(-PIANO.w), False) for k, p in dadi().items()]
    return out


def moti():
    r = lambda p: [round(c, 5) for c in p]  # noqa: E731
    f = fasi()
    out = {"asse": r(PIANO.w), "manovella": r(PIANO.p(*MANOVELLA, 0)), "fasi": f}
    for k in PERNI:
        c, asse, _ = cerniera(k)
        _, p, q = _leva(k, G0)
        out[k] = {"perno": r(PIANO.p(PERNI[k][0], PERNI[k][1], 0)), "cerniera": r(c), "asse_cerniera": r(asse), "perno_asta": r(PIANO.p(q[0], q[1], 0))}
    return out


if __name__ == "__main__":
    from cellula import scrivi
    m = moti()
    scrivi("tergi", sedi(), m)
    for j, n in ((1, "guida"), (3, "passeggero")):
        print("  ", n, "gira di", round(min(x[j] for x in m["fasi"]), 1), "e", round(max(x[j] for x in m["fasi"]), 2), "alzate", round(min(x[4 + (j + 1) // 2] for x in m["fasi"]), 2), round(max(x[4 + (j + 1) // 2] for x in m["fasi"]), 2))
