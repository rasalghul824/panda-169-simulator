"""Pinza freno anteriore destra, flottante, un pistoncino da 60. Supporto e perni esclusi.

Origine: asse del pistoncino, sulla bocca del cilindro. +Z = lato ruota, +Y = verso l'esterno del disco, -X = alto.
Prima il getto grezzo, poi le lavorazioni.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import freno_ant as F  # noqa: E402
import minuteria as M  # noqa: E402
from comune import (arco, chiudi, cilindro, come_fusione, estruso, fondi, interseca, materiale, normale_grana, posa,  # noqa: E402
                    rettangolo, rifinisci, sottrai, tornito, unisci, uv_cubica, vesti)
from mathutils import Vector  # noqa: E402  (dopo bpy)

ID = "pinza_freno_ant"
TUBO = F.POSTI["tubo"]["attacco"]                      # centro dell'appoggio dell'occhiello, dietro al cilindro
SPURGO = ((-18.0, 8.0, -47.0), (-46.0, 20.0, -47.0))   # in alto: l'aria sale li'


def verso(a, b):
    return (Vector(b) - Vector(a)).normalized()


def getto(q):
    rp, ri = q["raggio_asse_pistoncino"], q["raggio_interno_ponte"]
    re, gola, zd, m = ri + q["spessore_ponte"], q["apertura_gola"], q["apertura_gola"] + q["spessore_dita"], q["mezza_larghezza_ponte"]
    lc, rc, rb = q["lunghezza_corpo"], q["diametro_corpo"] / 2, q["diametro_bocca"] / 2
    corpo = tornito("getto", [(ri, -16), (re - 3, -16), (re, -12), *arco(re - 12, zd - 12, 12, 0, 90), (112, zd), (92, zd - 8), (92, gola - 0.6), (ri, gola - 0.6)], 256)
    posa(corpo, (0, -rp, 0))
    pianta = Polygon([(-m, 60), (-m, 4), (-m + 5, -27), (m - 5, -27), (m, 4), (m, 60)]).buffer(-7, 24).buffer(7, 24)
    interseca(corpo, estruso("pianta", list(pianta.exterior.coords)[:-1], -40, zd + 10))
    ang = [math.radians(a) for a in range(-18, 19, 3)]
    alto = [(math.sin(a) * (re - 1), math.cos(a) * (re - 1) - rp) for a in ang]
    fondi(corpo, estruso("spalle", alto + [(50, 20), (38, -8), (-38, -8), (-50, 20)], -16, -0.6 + 0.1))
    fondi(corpo, tornito("cilindro", [(0, -lc), (rc - 9, -lc), *arco(rc - 9, -lc + 9, 9, -90, 0), (rc, -14), (rb, -9), (rb, -0.4), (0, -0.4)], 96))
    # orecchie dei perni: una traversa sola dietro il cilindro
    x, y = F.POSTI["perni"][0], F.POSTI["perni"][1] - rp
    z1 = -q["arretramento_orecchie"]
    z0 = z1 - q["spessore_orecchie"]
    for s in (-1, 1):
        area = unary_union([Point(s * x, y).buffer(10.6, 48), Polygon([(s * 24, -16), (s * 52, 0), (s * (x + 1), y - 10.6), (s * (x - 4), y + 9.8), (s * 48, 30), (s * 24, 32)])])
        fondi(corpo, F.solido(area, z0 - 0.7, z1 + 0.7, raccordo=2.0))
    x, y, z = TUBO
    fondi(corpo, cilindro((x, y, z + 12), (x, y, z - 0.7), 11.0, 48, 1.0))
    a, b = SPURGO
    fondi(corpo, cilindro(a, b, 7.5, 40))
    come_fusione(corpo, 0.9, 14, 34000)
    return corpo


def lavora(corpo, q, lucido):
    def taglia(u):
        vesti(u, lucido)
        sottrai(corpo, u)

    rp, ri, gola, ra = q["raggio_asse_pistoncino"], q["raggio_interno_ponte"], q["apertura_gola"], q["diametro_cilindro"] / 2
    taglia(posa(tornito("gola", [(70, 0), (ri, 0), (ri, gola), (70, gola)], 256), (0, -rp, 0)))
    taglia(estruso("finestra", list(Polygon(rettangolo(-19, 19, 20, 70)).buffer(-3).buffer(3).exterior.coords)[:-1], 9, gola - 9))
    # tra le dita passa l'utensile che alesa il cilindro
    taglia(estruso("scasso", [(26 * math.cos(math.radians(g)), 26 * math.sin(math.radians(g)) - 2) for g in range(0, 181, 10)] + [(-26, -60), (26, -60)], gola - 1, gola + 40))
    p = q["profondita_cilindro"]
    taglia(tornito("alesaggio", [(0, -p), (ra - 1, -p), (ra, -p + 1), (ra, -15.5), (ra + 3, -15.5), (ra + 3, -11), (ra, -11), (ra, -5), (ra + 4.5, -5), (ra + 4.5, 2), (0, 2)], 128))
    x, y = F.POSTI["perni"][0], F.POSTI["perni"][1] - rp
    z1 = -q["arretramento_orecchie"]
    z0 = z1 - q["spessore_orecchie"]
    for s in (-1, 1):
        taglia(cilindro((s * x, y, z1), (s * x, y, z1 + 6), 12, 48, 0.1))
        taglia(cilindro((s * x, y, z0 - 6), (s * x, y, z0), 12, 48, 0.1))
        taglia(cilindro((s * x, y, z0 - 3), (s * x, y, z1 + 3), 4.4, 32, 0.1))
    x, y, z = TUBO
    taglia(cilindro((x, y, z), (x, y, z - 10), 14, 48, 0.1))
    v = M.quote("vite_tubo_ant")
    sotto = z - 2 * M.quote("rondella_tubo_ant")["spessore"] - M.quote("tubo_freno_ant")["spessore_occhiello"]
    taglia(posa(M.femmina(q["diametro_filetto_tubo"] / 2 + 0.1, q["passo_filetto_tubo"], z - 3, z + 10, sotto + v["lunghezza"] - M.FASE), (x, y, 0)))
    taglia(cilindro((x, y, z + 7), (x, y, -p + 3), 1.6, 24, 0.1))  # passaggio del liquido nel cilindro
    a, b = SPURGO
    v = verso(a, b)
    taglia(cilindro(b, tuple(Vector(b) + v * 8), 10, 40, 0.1))
    taglia(cilindro(tuple(Vector(b) - v * 14), tuple(Vector(b) + v * 2), 3.6, 32, 0.1))


def crea(variante="nuova"):
    q = M.quote(ID)
    usata = variante == "usata"
    corpo = getto(q)
    vesti(corpo, materiale("fusione", (0.13, 0.075, 0.05) if usata else (0.60, 0.60, 0.58), 0.25 if usata else 0.9, 0.88 if usata else 0.48, normale_grana("n_fusione", 0.10, 5)))
    lavora(corpo, q, materiale("lavorato", (0.30, 0.27, 0.25) if usata else (0.66, 0.66, 0.67), 1.0, 0.5 if usata else 0.3))
    chiudi(corpo)
    uv_cubica(corpo)
    gomma = materiale("gomma", (0.018, 0.018, 0.018), 0.0, 0.75 if usata else 0.55)
    zinco = materiale("zinco", (0.35, 0.28, 0.22) if usata else (0.72, 0.71, 0.66), 1.0, 0.5)
    ra = q["diametro_cilindro"] / 2
    pezzi = [corpo]
    for prof in ([(ra + 0.05, -4.9), (ra + 4.4, -4.9), (ra + 4.4, 0.0), (ra + 3.4, 0.9), (ra + 2.4, 0.0), (ra + 1.5, 0.9), (ra + 0.05, 0.2)],
                 [(ra + 0.05, -15.4), (ra + 2.9, -15.4), (ra + 2.9, -11.1), (ra + 0.05, -11.1)]):
        o = tornito("tenuta", prof, 96)
        vesti(o, gomma)
        pezzi.append(o)
    a, b = SPURGO
    gira = verso(a, b).to_track_quat("Z", "Y")
    vite = tornito("spurgo", [(0, -13), (3.5, -13), (3.5, 0.5), (5.2, 0.6), (5.2, 1.4), (2.0, 1.4), (0, 1.4)], 32)
    fondi(vite, tornito("esagono", [(0, 1), (5.8, 1), (6.35, 1.6), (6.35, 6.4), (5.8, 7), (0, 7)], 6))
    fondi(vite, tornito("ogiva", [(0, 6), (3.0, 6), (3.0, 11), (2.5, 11.6), (3.3, 13), (2.4, 16), (0, 16)], 24))
    vesti(posa(vite, b, gira), zinco)
    cappuccio = tornito("cappuccio", [(3.4, 7.3), (4.6, 7.3), (4.8, 15), (4.0, 19), (0, 19), (0, 16.4), (2.6, 16.4), (3.5, 13), (3.4, 11)], 24)
    vesti(posa(cappuccio, b, gira), gomma)
    for o in (vite, cappuccio):
        chiudi(o)
    ogg = unisci([*pezzi, vite, cappuccio], ID)
    rifinisci(ogg, 40)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
