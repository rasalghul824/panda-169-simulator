"""Tubo flessibile del freno anteriore, disteso. z=0 = punta del raccordo maschio (pinza), +Z verso la scocca.

Il gioco lo piega con TuboFlessibile: servono anelli fitti lungo tutta la parte in gomma.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comune import carica, chiudi, crepe, esporta, fondi, materiale, rifinisci, scena_vuota, tornito, unisci, vesti  # noqa: E402

ID = "tubo_freno_ant"
GONFIO = (120, 28, 3.2)  # centro, semilunghezza e altezza del rigonfiamento


def esagono(chiave, z0, z1):
    e = chiave / math.sqrt(3)
    return tornito("esagono", [(0, z0), (e - 1, z0), (e, z0 + 0.7), (e, z1 - 0.7), (e - 1, z1), (0, z1)], 6)


def filettato(raggio, passo, n, z0=0.0):
    """Creste a mezzo passo: si incastrano nelle gole dei fori di pinza e raccordi."""
    p = []
    for i in range(n):
        p += [(raggio - 0.62 * passo, z0 + (i + 0.5) * passo), (raggio - 0.1, z0 + (i + 1) * passo)]
    return p


def maschio_pinza(q):
    r, lf = q["diametro_filetto"] / 2, q["lunghezza_filetto_maschio"]
    o = tornito("maschio", [(0, 12), (1.4, 12), (1.4, 0), (2.4, 0), *filettato(r, q["passo_filetto"], 10), (r - 0.7, 10.6), (r - 0.7, lf + 1),
                            (6.4, lf + 1), (6.4, 23), (7.2, 23.6), (7.2, 27), (6.7, 28.2), (6.7, 29.8), (7.2, 31), (7.2, 34), (6.7, 35.2),
                            (6.7, 36.6), (7.2, 37.4), (6.6, 40), (0, 40)], 48)
    fondi(o, esagono(q["chiave_maschio"], lf, lf + 8))
    return o


def femmina(q):
    n, r, z0 = q["lunghezza"], q["diametro_filetto"] / 2, q["fine_guaina"] - 12
    lf = q["lunghezza_filetto_femmina"]
    foro = [(0, n - lf - 2), (1.4, n - lf - 2), (1.4, n - lf - 0.3), (r - 0.55, n - lf)]
    for i in range(int(lf)):
        foro += [(r - 0.55, n - lf + i + 0.1), (r, n - lf + i + 0.6)]
    foro += [(r + 0.2, n)]
    # Gola per la molletta che tiene il raccordo sulla staffa della scocca.
    o = tornito("femmina", foro + [(8.0, n), (8.4, n - 0.4), (8.4, n - 3.5), (7.0, n - 3.7), (7.0, n - 6.0), (8.4, n - 6.2), (8.4, n - 9), (7.4, n - 9.3), (7.4, z0), (0, z0)], 48)
    fondi(o, esagono(q["chiave_femmina"], n - 15, n - 9.1))
    return o


def gomma(q, gonfio):
    r, zg, rg = q["diametro_esterno"] / 2, q["posizione_gommino"], q["diametro_gommino"] / 2
    ra, z1, z2 = q["diametro_guaina"] / 2, q["inizio_guaina"], q["fine_guaina"]

    def raggio(z):
        c, m, h = GONFIO
        return r + (h * math.cos((z - c) / m * math.pi / 2) ** 2 if gonfio and abs(z - c) < m else 0)

    def tratto(a, b, f):
        n = round((b - a) / 3)
        return [(f(a + (b - a) * i / n), a + (b - a) * i / n) for i in range(n + 1)]

    p = [(0, 38)] + tratto(38, zg - 12.5, raggio)
    p += [(8, zg - 12), (8, zg - 6.5), (rg - 1, zg - 6.5), (rg, zg - 5.5), (rg, zg - 3), (rg - 1, zg - 2), (10, zg - 2), (10, zg + 2),
          (rg - 1, zg + 2), (rg, zg + 3), (rg, zg + 5.5), (rg - 1, zg + 6.5), (8, zg + 6.5), (8, zg + 12)]
    p += tratto(zg + 12.5, z1 - 0.5, lambda z: r)
    return tornito("gomma", p + tratto(z1, z2, lambda z: ra) + [(0, z2)], 40)


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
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
    raccordi = [maschio_pinza(q), femmina(q)]
    for o in [g, *raccordi]:
        if o is not g:
            vesti(o, metallo)
        chiudi(o)
    ogg = unisci([g, *raccordi], ID)
    rifinisci(ogg, 35)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
