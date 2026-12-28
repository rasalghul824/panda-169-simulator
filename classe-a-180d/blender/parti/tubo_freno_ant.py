"""Tubo flessibile del freno anteriore, disteso. z=0 = centro dell'occhiello (pinza), +Z verso la scocca. L'asse dell'occhiello e' X.

Il gioco lo piega con TuboFlessibile: servono anelli fitti lungo tutta la parte in gomma.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import chiudi, cilindro, crepe, fondi, materiale, rifinisci, sottrai, tornito, unisci, vesti  # noqa: E402

ID = "tubo_freno_ant"
GONFIO = (150, 30, 3.4)   # centro, semilunghezza e altezza della bolla
MANICOTTO = (232, 260)    # guaina che protegge dallo sfregamento
FASCETTA = (452, 470)


def occhiello(q):
    re, ri, s = q["diametro_occhiello"] / 2, q["diametro_foro_occhiello"] / 2, q["spessore_occhiello"] / 2
    o = cilindro((-s, 0, 0), (s, 0, 0), re, 64, 0.6)
    fondi(o, tornito("collo", [(0, 6.5), (4.6, 6.5), (4.6, 11), (3.3, 14), (3.3, 21), (6.4, 22), (7.0, 22.6), (7.0, 27), (6.4, 28), (6.4, 30), (7.0, 31), (7.0, 35), (6.4, 36),
                              (6.4, 38), (7.0, 39), (7.0, 43), (6.4, 44.4), (0, 44.4)], 48))
    sottrai(o, cilindro((-s - 3, 0, 0), (s + 3, 0, 0), ri, 64, 0.1))
    return o


def femmina(q):
    n, r, z0 = q["lunghezza_totale"], q["diametro_filetto"] / 2, q["fine_guaina"] - 6
    lf = q["lunghezza_filetto_femmina"]
    o = tornito("femmina", [(0, n), (8.0, n), (8.4, n - 0.4), (8.4, n - 3.5), (7.0, n - 3.7), (7.0, n - 6.0), (8.4, n - 6.2), (8.4, n - 9), (7.4, n - 9.3), (7.4, z0), (0, z0)], 48)
    fondi(o, M.esagono(q["chiave_femmina"], n - 16, n - 9.1))
    # le gole cadono sulle creste del raccordo rigido, che entra fino in fondo: prima cresta a FASE dal fondo
    sottrai(o, M.femmina(r + 0.1, q["passo_filetto"], n - lf, n + 4, n - lf + M.FASE))
    return o


def gomma(q, gonfio):
    r, zg, rg, z2 = q["diametro_esterno"] / 2, q["posizione_gommino"], q["diametro_gommino"] / 2, q["fine_guaina"]

    def raggio(z):
        c, m, h = GONFIO
        return r + (h * math.cos((z - c) / m * math.pi / 2) ** 2 if gonfio and abs(z - c) < m else 0)

    def tratto(a, b, f=lambda z: r):
        n = max(2, round((b - a) / 3))
        return [(f(a + (b - a) * i / n), a + (b - a) * i / n) for i in range(n + 1)]

    def disco(a, b):
        return [(rg - 1, a), (rg, a + 1), (rg, b - 1), (rg - 1, b)]

    p = [(0, 41.5)] + tratto(41.5, MANICOTTO[0] - 0.5, raggio)
    p += [(9.5, MANICOTTO[0]), (11.5, MANICOTTO[0] + 1), (11.5, MANICOTTO[0] + 3), (9.5, MANICOTTO[0] + 4)] + tratto(MANICOTTO[0] + 4.5, MANICOTTO[1] - 0.5, lambda z: 8.2) + tratto(MANICOTTO[1], zg - 12)
    p += disco(zg - 11, zg - 2) + [(10, zg - 1.9), (10, zg + 1.9)] + disco(zg + 2, zg + 11) + tratto(zg + 11.5, zg + 26) + disco(zg + 26.5, zg + 35)
    p += tratto(zg + 35.5, FASCETTA[0] - 0.5) + tratto(FASCETTA[0], FASCETTA[1], lambda z: 7.6) + tratto(FASCETTA[1] + 0.5, z2 - 2)
    return tornito("gomma", p + [(0, z2 - 2)], 40)


def crea(variante="nuovo"):
    q = M.quote(ID)
    vecchio = variante != "nuovo"
    g = gomma(q, variante == "gonfio")
    if variante == "screpolato":
        colore, normali = crepe("t_crepe", 41)
        for d in g.data.uv_layers.active.data:  # una ripetizione ogni 60 mm
            d.uv[1] /= 6
        vesti(g, materiale("gomma", (0.05, 0.05, 0.05), 0, 0.85, normali, colore))
    else:
        vesti(g, materiale("gomma", (0.02, 0.02, 0.02), 0, 0.7 if vecchio else 0.5))
    metallo = materiale("zinco", (0.45, 0.38, 0.30) if vecchio else (0.72, 0.71, 0.66), 1.0, 0.5 if vecchio else 0.28)
    capi = [occhiello(q), femmina(q)]
    for o in capi:
        vesti(o, metallo)
    for o in [g, *capi]:
        chiudi(o)
    ogg = unisci([g, *capi], ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
