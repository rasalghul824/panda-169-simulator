"""La semiasse montata come fa game/script/semiasse.gd, nel sistema del disco. Chi cambia uno cambia l'altro.

Il giunto della ruota gira attorno a un punto fermo. Il tulipano sta sull'auto: i rulli ci scorrono dentro finche' l'albero resta lungo uguale.
"""
import numpy as np

import braccio as B
import gamba as G
import misure as M

S = M.scheda("semiasse_ant")
Q = {k: v["valore"] for k, v in S["quote"].items()}
P = G.P["semiasse"]
PARTI = {"giunto": "giunto", "fascetta_giunto": "giunto", "albero": "barra", "fascetta_albero": "barra", "interno": "interno", "fascetta_interno": "interno"}
FERMO, CODA = 16.0, 78.0   # cuffia ruota: dal centro del giunto, dove finisce il bordo largo e dove comincia quello stretto
FERMO2, CODA2 = -1.0, 58.0  # cuffia cambio: dal bordo del tulipano verso la ruota
TULIPANO = 39.0


def corda(sinistra=False):
    """Distanza tra i centri dei due giunti: non cambia mai."""
    return Q["tra_i_giunti"] + (Q["lunghezza_sinistra"] - Q["lunghezza"] if sinistra else 0.0)


def ruota_su(v, u):
    """La rotazione piu' corta che porta il verso v su u."""
    v, u = v / np.linalg.norm(v), u / np.linalg.norm(u)
    a = np.cross(v, u)
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + k + k @ k / (1 + v @ u)


def attorno_a(r, da, a):
    """Rotazione r che porta il punto `da` in `a`."""
    t = np.eye(4)
    t[:3, :3], t[:3, 3] = r, np.array(a) - r @ np.array(da)
    return t


class Semiasse:
    def __init__(self, posa, fuori=0.0, giu=0.0, sinistra=False):
        n = corda(sinistra)
        o0 = np.array([0, 0, P["battuta"] - Q["centro_giunto_ruota"]])
        x, y = P["interno"]
        c0 = np.array([x, y, o0[2] - np.sqrt(n * n - x * x - y * y)])
        z = np.array([0, 0, 1.0])
        auto = posa.auto
        dritto = auto[:3, :3] @ z
        base = B.porta(auto, c0)
        verso = z
        if fuori == 0:
            w = base - o0
            self.scorre = -(w @ dritto) - np.sqrt((w @ dritto) ** 2 - w @ w + n * n)
            o, t = o0, base + dritto * self.scorre
        else:
            self.scorre = -P["rientra"] * fuori
            su = B.Posa(0.0, 0.0, 1.0, fuori=fuori).auto   # com'era prima di abbassare il montante: il codolo esce diritto
            t = B.porta(su, c0 + z * self.scorre)
            o = np.array([0, 0, t[2] + np.sqrt(n * n - t[0] ** 2 - t[1] ** 2)])
            k = min(1.0, giu / G.P["abbassa"] / P["presto"])
            r = su[:3, :3].T   # verso e barra visti dall'auto: poi restano legati a lei
            u0, v0 = r @ (o - t) / n, r @ z
            a, b = np.tan(np.radians(P["legata"]))
            u1, v1 = np.array([a, b, 1.0]), np.array(P["codolo_legato"])
            u = u0 * (1 - k) + u1 / np.linalg.norm(u1) * k
            v = v0 * (1 - k) + v1 / np.linalg.norm(v1) * k
            t = B.porta(auto, c0 + z * self.scorre)
            o = t + auto[:3, :3] @ u / np.linalg.norm(u) * n
            verso = auto[:3, :3] @ v / np.linalg.norm(v)
        u = (o - t) / n
        c1 = np.array([0, 0, -Q["centro_giunto_ruota"]])
        self.giunto = attorno_a(ruota_su(z, verso), c1, o)
        self.barra = attorno_a(ruota_su(z, u), c1, o)
        self.interno = auto @ attorno_a(np.eye(3), c1 - z * n, c0)
        self.piega_ruota = np.degrees(np.arccos(np.clip(u @ verso, -1, 1)))
        self.piega_cambio = np.degrees(np.arccos(np.clip(u @ dritto, -1, 1)))
        self.corda = n

    def cuffia(self, m, da, a, inizio, fine):
        """Le pieghe si dividono la strada: il bordo largo segue un pezzo, quello stretto l'altro. inizio, fine: z nel pezzo disteso."""
        k = np.clip((m.vertices[:, 2] - inizio) / (fine - inizio), 0, 1)
        k = (k * k * (3 - 2 * k))[:, None]
        v = np.c_[m.vertices, np.ones(len(m.vertices))]
        out = m.copy()
        out.vertices = (v @ da.T)[:, :3] * (1 - k) + (v @ a.T)[:, :3] * k
        return out


def montata(posa, variante="nuova", fuori=0.0, giu=0.0, sinistra=False):
    """{nome: mesh} e la Semiasse che dice le pieghe."""
    s = Semiasse(posa, fuori, giu, sinistra)
    d = {"varianti": {k: {"modello": v["modello_sx" if sinistra else "modello"]} for k, v in S["varianti"].items()}}
    out = {}
    for n, m in M.solidi(d, variante).items():
        m = G.al_disco(m)
        c1 = -Q["centro_giunto_ruota"]
        if n == "cuffia_ruota":
            m = s.cuffia(m, s.giunto, s.barra, c1 - FERMO, c1 - CODA)
        elif n == "cuffia_cambio":
            alto = c1 - s.corda + TULIPANO
            m = s.cuffia(m, s.interno, s.barra, alto + FERMO2, alto + CODA2)
        else:
            m.apply_transform(getattr(s, PARTI[n]))
        out["semiasse " + n] = m
    return out, s


def vite():
    """La vite che la tira contro il mozzo, col posto nel sistema del disco."""
    d = M.scheda("vite_semiasse_ant")
    s = M.solidi(d, "nuova")
    return G.al_disco(M.insieme(s, *s)).apply_translation([0, 0, P["battuta"] + Q["lunghezza_codolo"] + 2.0])


def esce(tappa, mezzo):
    """Spostamento lungo la strada di uscita: x, y, z e due giri attorno al punto di mezzo della semiasse. Come in avantreno.gd."""
    a, b = np.radians(tappa[3:])
    x = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
    return attorno_a(x @ y, mezzo, np.array(mezzo) + tappa[:3])
