"""Scatola dello sterzo meccanica: tubo, corpo del pignone, cremagliera e pignone a denti veri. Nasce in sede (blender/auto.py)."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import ACCIAIO, ALLUMINIO, NERO, asta, b, blocco, finito, giro, lungo, meno, somma  # noqa: E402
from comune import estruso, posa, sottrai  # noqa: E402
from minuteria import femmina, genera, quote  # noqa: E402
from sterzo import CENTRO, CREMAGLIERA, DENTE, NORMALE, PASSO, PIANO, PIGNONE, PUNTA_PIGNONE, RAGGIO  # noqa: E402
from mathutils import Matrix  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402

ID = "scatola_sterzo_ant"
Y = (0, 1, 0)
TESTA, PIEDE = 0.31 * PASSO, 0.40 * PASSO  # sopra e sotto la linea di contatto
GIOCO = 0.12
FASCIA = 12.0  # collare su cui stringe la cuffia


def telaio(o):
    """Porta un disegno nel piano (dente, normale) alla sua posizione sull'auto."""
    m = Matrix([[*b(c)] for c in (DENTE, NORMALE, DENTE.cross(NORMALE))]).transposed()
    return lambda ogg: posa(ogg, b(o), m.to_quaternion())


def vano(k, cresce=0.0):
    """Vuoto tra due denti della cremagliera, con i fianchi a 20 gradi."""
    t = math.tan(math.radians(20))
    alto, basso = PASSO / 4 + TESTA * t + cresce, PASSO / 4 - PIEDE * t + cresce
    c = k * PASSO
    return Polygon([(c - alto - t, TESTA + 1), (c - basso, -PIEDE), (c + basso, -PIEDE), (c + alto + t, TESTA + 1)])


def pignone_2d(denti):
    """Il pignone e' cio' che resta facendolo rotolare sulla cremagliera: ingrana per costruzione."""
    forma = Point(0, 0).buffer(RAGGIO + PIEDE - 0.35, 64)
    pieno = Polygon([(-60, -8), (60, -8), (60, TESTA), (-60, TESTA)])
    for k in range(-9, 10):
        pieno = pieno.difference(vano(k, -GIOCO / 2))
    for i in range(-40, 41):
        a = i / 40 * 1.3
        pezzo = affinity.translate(pieno, -a * RAGGIO, -RAGGIO)
        forma = forma.difference(affinity.rotate(pezzo, a, origin=(0, 0), use_radians=True))
    # La passata copre pochi denti: uno solo, ripetuto, li fa tutti uguali.
    m = math.pi / denti
    spicchio = Polygon([(0, 0)] + [(40 * math.sin(m * t), -40 * math.cos(m * t)) for t in (-1, -0.5, 0, 0.5, 1)])
    dente = forma.intersection(spicchio)
    from shapely.ops import unary_union
    return unary_union([affinity.rotate(dente, 2 * m * i, origin=(0, 0), use_radians=True).buffer(0.01) for i in range(denti)]).buffer(-0.01)


def crea(variante="nuova"):
    q = quote(ID)
    x, yc, z = CREMAGLIERA
    r, mezza = q["diametro_cremagliera"] / 2, q["lunghezza_cremagliera"] / 2
    corpo, foro = q["lunghezza_corpo"] / 2, q["distanza_fori"] / 2
    p = lambda y: (x, yc + y, z)  # noqa: E731
    # Cremagliera: spianata dal lato del pignone, denti obliqui, fori filettati per gli snodi.
    barra = asta(p(-mezza), p(mezza), r, 64, 1)
    m, t = telaio(CENTRO - NORMALE * RAGGIO), quote("tirante_sterzo_ant")
    n = 14
    sottrai(barra, m(estruso("piano", [(-(n + 1) * PASSO, TESTA), ((n + 1) * PASSO, TESTA), ((n + 1) * PASSO, 20), (-(n + 1) * PASSO, 20)], -30, 30)))
    for k in range(-n, n + 1):
        sottrai(barra, m(estruso("vano", list(vano(k).exterior.coords)[:-1], -31, 31)))
    for s in (-1, 1):
        rf, pf = t["diametro_filetto_snodo"] / 2, t["passo_filetto_snodo"]
        u = femmina(rf + 0.12, pf, -t["lunghezza_filetto_snodo"] - 4, 3, -t["lunghezza_filetto_snodo"] + 1.0, 48)
        sottrai(barra, posa(u, b(p(s * mezza)), b((0, s, 0)).to_track_quat("Z", "Y")))
    # Pignone: stelo, dentatura, stelo rigato per il giunto.
    ps = q["diametro_stelo"] / 2
    pig = telaio(CENTRO)(estruso("pignone", list(pignone_2d(int(q["denti_pignone"])).simplify(0.01).exterior.coords)[:-1], -17, 17, 0))
    stelo = giro([(0, -28), (5.4, -28), (6, -27.4), (6, -16), (6, 16), (ps, 18), (ps, 99.5), (ps - 1, 101), (0, 101)], CENTRO, PIGNONE)
    pig = somma([pig, stelo])
    meno(pig, [giro([(ps - 1.3, 77.6), (ps + 5, 77), (ps + 5, 87), (ps - 1.3, 86.4)], CENTRO, PIGNONE)])  # gola per il bullone del giunto
    # Corpo: tubo, collari per le cuffie, pozzetto del pignone, due orecchie.
    rt = q["diametro_tubo"] / 2
    guscio = asta(p(-corpo + 1), p(corpo - 1), rt, 64, 0.5)
    pezzi = [giro([(0, 0), (27.0, 0), (27.4, 0.5), (27.4, FASCIA - 1), (rt + 1, FASCIA + 6), (0, FASCIA + 6)], p(s * corpo), (0, -s, 0), 64) for s in (-1, 1)]
    pezzi.append(giro([(0, -36), (17, -36), (18.5, -34), (18.5, 30), (16, 34), (16, 58), (15, 60), (0, 60)], CENTRO, PIGNONE, 64))
    # Pressacremagliera: tappo dal lato opposto al pignone.
    pezzi.append(giro([(0, 0), (19, 0), (19, 30), (15.5, 31), (15.5, 35), (0, 35)], (x, CENTRO.y, z), -NORMALE, 48))
    h = q["altezza_orecchie"]
    for s in (-1, 1):
        ox, oz = x + 14, z + q["indietro_fori"]
        pezzi.append(asta((ox - h / 2, yc + s * foro, oz), (ox + h / 2, yc + s * foro, oz), 10, 48, 0.6))
        pezzi.append(blocco((ox, yc + s * foro, z + q["indietro_fori"] / 2 + 3), (h / 2 - 2, 9, q["indietro_fori"] / 2 - 3), 1.5))
    guscio = somma([guscio] + pezzi)
    vuoti = [asta(p(-corpo - 20), p(corpo + 20), r + 0.6, 64, 0.1),
             giro([(0, -30), (13.2, -30), (13.2, 20), (ps + 0.6, 21), (ps + 0.6, 80), (0, 80)], CENTRO, PIGNONE)]
    vuoti += [asta((x - 40, yc + s * foro, z + q["indietro_fori"]), (x + 60, yc + s * foro, z + q["indietro_fori"]), q["diametro_fori"] / 2, 48, 0.1) for s in (-1, 1)]
    meno(guscio, vuoti)
    vecchia = variante != "nuova"
    tappo = giro([(0, 35.05), (9, 35.05), (9, 41), (0, 41)], (x, CENTRO.y, z), -NORMALE, 6)
    alluminio = ALLUMINIO if not vecchia else ((0.36, 0.34, 0.31), 0.7, 0.7)
    ferro = ACCIAIO if not vecchia else ((0.35, 0.24, 0.17), 0.6, 0.65)
    return finito(ID, [(guscio, "alluminio", alluminio), (barra, "cremagliera", ferro), (pig, "pignone", ACCIAIO), (tappo, "tappo", NERO)])


if __name__ == "__main__":
    genera(ID, crea)
