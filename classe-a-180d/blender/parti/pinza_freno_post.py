"""Pinza freno posteriore destra, flottante, un pistoncino da 38, col posto per il motorino. Supporto, perni e motorino esclusi.

Origine: asse del pistoncino, sulla bocca del cilindro. +Z = lato ruota, +Y = verso l'esterno del disco (indietro), +X = alto. Forma da foto (docs/parti/freno_post.md).
"""
import math
import sys
from pathlib import Path

from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import freno_post as R  # noqa: E402
import minuteria as M  # noqa: E402
from comune import (arco, chiudi, cilindro, come_fusione, estruso, fondi, interseca, materiale, normale_grana, posa,  # noqa: E402
                    rettangolo, rifinisci, sottrai, tornito, unisci, uv_cubica, vesti)
from mathutils import Matrix, Vector  # noqa: E402  (dopo bpy)

ID = "pinza_freno_post"
TUBO = R.POSTI["tubo"]["attacco"]                    # centro dell'appoggio dell'occhiello, sul dorso: la vite forata entra verso l'asse ruota
SPURGO = ((19.0, 12.0, -20.0), (25.0, 34.0, -20.0))  # in alto: l'aria sale li'
VITI_MOTORINO = [tuple(v) for v in R.POSTI["viti_motorino"]]  # x, y, nel sistema della pinza


def orecchia(s, x, y):
    return unary_union([Point(s * x, y).buffer(10.6, 48), Polygon([(s * 12, -4), (s * 24, 8), (s * 42, 10.5), (s * (x - 4), y - 9.8), (s * (x + 1), y + 10.6), (s * (x - 10), y + 9), (s * 38, 26), (s * 12, 26)])])


def getto(q):
    rp, ri, gola = q["raggio_asse_pistoncino"], q["raggio_interno_ponte"], q["apertura_gola"]
    re, zd, m = ri + q["spessore_ponte"], gola + q["spessore_dita"], q["mezza_larghezza_ponte"]
    lc, rc, rb = q["lunghezza_corpo"], q["diametro_corpo"] / 2, q["diametro_bocca"] / 2
    corpo = tornito("getto", [(ri, -16), (re - 3, -16), (re, -12), *arco(re - 10, zd - 10, 10, 0, 90), (112, zd), (95.5, zd - 6), (95.5, gola - 0.6), (ri, gola - 0.6)], 256)
    posa(corpo, (0, -rp, 0))
    pianta = Polygon([(-m, 60), (-m, 2), (-m + 4, -20), (m - 4, -20), (m, 2), (m, 60)]).buffer(-6, 24).buffer(6, 24)
    interseca(corpo, estruso("pianta", list(pianta.exterior.coords)[:-1], -40, zd + 10))
    ang = [math.radians(a) for a in range(-16, 17, 4)]
    alto = [(math.sin(a) * (re - 1), math.cos(a) * (re - 1) - rp) for a in ang]
    fondi(corpo, estruso("spalle", alto + [(36, 16), (24, -8), (-24, -8), (-36, 16)], -16, -0.5))
    # avvallamento tra le due dita, come in foto
    sottrai(corpo, estruso("valle", [(-13, re - rp - 9), (13, re - rp - 9), (22, re - rp + 6), (-22, re - rp + 6)], -8, zd + 5))
    fondi(corpo, tornito("cilindro", [(0, -lc), (rc - 3, -lc), (rc, -lc + 3), (rc, -11), (rb, -7), (rb, -0.4), (0, -0.4)], 96))
    x, y = R.POSTI["perni"][0], R.POSTI["perni"][1] - rp
    z1 = -q["arretramento_orecchie"]
    z0 = z1 - q["spessore_orecchie"]
    for s in (-1, 1):
        fondi(corpo, R.solido(orecchia(s, x, y), z0 - 0.7, z1 + 0.7, raccordo=2.0))
    for x, y in VITI_MOTORINO:
        fondi(corpo, cilindro((x, y, -lc), (x, y, -lc + 15), 7.0, 40, 1.0))
        fondi(corpo, estruso("costola", [(0, 0), (x + y * 0.17, y - x * 0.17), (x - y * 0.17, y + x * 0.17)], -lc + 1, -lc + 13))
    x, y, z = TUBO
    fondi(corpo, cilindro((x, 8, z), (x, y + 0.7, z), 10.5, 48, 1.0))
    a, b = SPURGO
    fondi(corpo, cilindro(a, b, 7.0, 40))
    come_fusione(corpo, 0.9, 12, 32000)
    return corpo


def lavora(corpo, q, lucido):
    def taglia(u):
        vesti(u, lucido)
        sottrai(corpo, u)

    rp, ri, gola, ra, mf = q["raggio_asse_pistoncino"], q["raggio_interno_ponte"], q["apertura_gola"], q["diametro_cilindro"] / 2, q["mezza_finestra"]
    lc = q["lunghezza_corpo"]
    taglia(posa(tornito("gola", [(70, 0), (ri, 0), (ri, gola), (70, gola)], 256), (0, -rp, 0)))
    taglia(estruso("finestra", list(Polygon(rettangolo(-mf, mf, 15, 60)).buffer(-3).buffer(3).exterior.coords)[:-1], 7, gola - 13))
    taglia(estruso("scasso", [(mf * math.cos(math.radians(g)), 9 + 10 * math.sin(math.radians(g))) for g in range(0, 181, 10)] + [(-mf, -60), (mf, -60)], gola - 1, gola + 40))
    p = q["profondita_cilindro"]
    taglia(tornito("alesaggio", [(0, -p), (ra - 1, -p), (ra, -p + 1), (ra, -13.5), (ra + 2.6, -13.5), (ra + 2.6, -9.5), (ra, -9.5), (ra, -4.5), (ra + 4, -4.5), (ra + 4, 2), (0, 2)], 128))
    taglia(cilindro((0, 0, -lc - 5), (0, 0, -p + 3), M.quote("alberino_freno_post")["diametro_vite"] / 2 + 0.3, 48, 0.1))  # da qui entra la vite del motorino
    taglia(estruso("dorso", [(-90, -60), (90, -60), (90, 60), (-90, 60)], -lc - 20, -lc))
    x, y = R.POSTI["perni"][0], R.POSTI["perni"][1] - rp
    z1 = -q["arretramento_orecchie"]
    z0 = z1 - q["spessore_orecchie"]
    for s in (-1, 1):
        taglia(cilindro((s * x, y, z1), (s * x, y, z1 + 6), 12, 48, 0.1))
        taglia(cilindro((s * x, y, z0 - 6), (s * x, y, z0), 12, 48, 0.1))
        taglia(cilindro((s * x, y, z0 - 3), (s * x, y, z1 + 3), 4.4, 32, 0.1))
    for x, y in VITI_MOTORINO:
        taglia(cilindro((x, y, -lc - 3), (x, y, -lc + 13.3), 3.05, 32, 0.1))
    x, y, z = TUBO
    taglia(cilindro((x, y, z), (x, y + 12, z), 13, 48, 0.1))
    v = M.quote("vite_tubo_ant")
    sotto = 2 * M.quote("rondella_tubo_ant")["spessore"] + M.quote("tubo_freno_post")["spessore_occhiello"]
    foro = M.femmina(q["diametro_filetto_tubo"] / 2 + 0.1, q["passo_filetto_tubo"], -11, 3, sotto - v["lunghezza"] + M.FASE)
    foro.data.transform(Matrix.Translation((x * 0.001, y * 0.001, z * 0.001)) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))))  # +Z della vite -> +Y
    taglia(foro)
    taglia(cilindro((x, y - 8, z), (x + 5, 9, z), 1.6, 24, 0.1))  # passaggio del liquido nel cilindro
    a, b = SPURGO
    d = (Vector(b) - Vector(a)).normalized()
    taglia(cilindro(b, tuple(Vector(b) + d * 8), 10, 40, 0.1))
    taglia(cilindro(tuple(Vector(b) - d * 14), tuple(Vector(b) + d * 2), 3.6, 32, 0.1))


def crea(variante="nuova"):
    q = M.quote(ID)
    usata = variante != "nuova"
    corpo = getto(q)
    vesti(corpo, materiale("fusione", (0.13, 0.075, 0.05) if usata else (0.60, 0.60, 0.58), 0.25 if usata else 0.9, 0.88 if usata else 0.48, normale_grana("n_fusione", 0.10, 5)))
    lavora(corpo, q, materiale("lavorato", (0.30, 0.27, 0.25) if usata else (0.66, 0.66, 0.67), 1.0, 0.5 if usata else 0.3))
    chiudi(corpo)
    uv_cubica(corpo)
    gomma = materiale("gomma", (0.018, 0.018, 0.018), 0.0, 0.75 if usata else 0.55)
    zinco = materiale("zinco", (0.35, 0.28, 0.22) if usata else (0.72, 0.71, 0.66), 1.0, 0.5)
    ra = q["diametro_cilindro"] / 2
    pezzi = [corpo]
    for prof in ([(ra + 0.05, -4.4), (ra + 3.9, -4.4), (ra + 3.9, 0.0), (ra + 3.0, 0.8), (ra + 2.1, 0.0), (ra + 1.3, 0.8), (ra + 0.05, 0.2)],
                 [(ra + 0.05, -13.4), (ra + 2.5, -13.4), (ra + 2.5, -9.6), (ra + 0.05, -9.6)]):
        o = tornito("tenuta", prof, 96)
        if variante == "bloccata" and prof[0][1] == -4.4:  # cuffia strappata: manca un pezzo, e la ruggine e' entrata
            sottrai(o, estruso("strappo", [(8, 12), (3, 30), (17, 30), (20, 9)], -6, 3))
        vesti(o, gomma)
        pezzi.append(o)
    if variante == "bloccata":
        o = tornito("ruggine", [(ra - 0.02, -4.3), (ra + 0.9, -4.3), (ra + 0.02, -2.6)], 48)
        sottrai(o, estruso("resto", [(-40, -40), (40, -40), (40, 4), (-40, 17)], -8, 3))
        vesti(o, materiale("ruggine", (0.30, 0.12, 0.05), 0.0, 0.95))
        pezzi.append(o)
    a, b = SPURGO
    gira = (Vector(b) - Vector(a)).normalized().to_track_quat("Z", "Y")
    vite = tornito("spurgo", [(0, -13), (3.5, -13), (3.5, 0.5), (5.2, 0.6), (5.2, 1.4), (2.0, 1.4), (0, 1.4)], 32)
    fondi(vite, tornito("esagono", [(0, 1), (5.2, 1), (5.75, 1.6), (5.75, 5.4), (5.2, 6), (0, 6)], 6))
    fondi(vite, tornito("ogiva", [(0, 5), (3.0, 5), (3.0, 9), (2.5, 9.6), (3.3, 11), (2.4, 13), (0, 13)], 24))
    vesti(posa(vite, b, gira), zinco)
    cappuccio = tornito("cappuccio", [(3.4, 6.3), (4.6, 6.3), (4.8, 12.5), (4.0, 15.5), (0, 15.5), (0, 13.4), (2.6, 13.4), (3.5, 11), (3.4, 9)], 24)
    vesti(posa(cappuccio, b, gira), gomma)
    for o in (vite, cappuccio):
        chiudi(o)
    ogg = unisci([*pezzi, vite, cappuccio], ID)
    rifinisci(ogg, 40)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
