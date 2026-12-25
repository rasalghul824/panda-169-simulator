"""Pinza freno anteriore destra, Bendix flottante a un pistoncino da 48 mm. Supporto escluso.

Origine: asse del pistoncino, sulla bocca del cilindro (z=0). +Z = lato ruota, +Y = verso l'esterno del disco.
Il perno di guida e' a -X, la forcella del perno inferiore a +X. L'asse ruota passa per y = -raggio_asse_pistoncino.
Come nella realta': prima il getto grezzo, poi le lavorazioni di macchina.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import Polygon

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comune import (arco, carica, chiudi, cilindro, come_fusione, curva, esporta, estruso, fondi, interseca,  # noqa: E402
                    materiale, normale_grana, posa, rettangolo, rifinisci, scena_vuota, sottrai, tornito,
                    unisci, uv_cubica, vesti)

ID = "pinza_freno_ant"


def getto(q):
    """Forma grezza di fusione: cilindro, spalle, ponte con le dita, guida, attacchi."""
    rw, ri = q["raggio_asse_pistoncino"], q["raggio_interno_ponte"]
    re, gola = ri + q["spessore_ponte"], q["apertura_gola"]
    zd, mezzo = gola + q["spessore_dita"], q["larghezza_ponte"] / 2
    lc, rc, rb = q["lunghezza_corpo_cilindro"], q["diametro_esterno_cilindro"] / 2, q["diametro_bocca"] / 2

    # Ponte e dita: un profilo a L ruotato attorno all'asse ruota, poi ritagliato.
    corpo = tornito("getto", [(ri, -15), (re, -15), *arco(re - 13, zd - 13, 13, 0, 90), (103, zd), (76, zd - 9),
                              (76, gola - 0.5), (ri, gola - 0.5)], 256)
    posa(corpo, (0, -rw, 0))
    sagoma = [(-mezzo, 45), (-mezzo, 8, 1), (-37, -19, 1), (37, -19, 1), (mezzo, 8, 1), (mezzo, 45)]
    pianta = Polygon([p[:2] for p in sagoma]).buffer(-9, 32).buffer(9, 32)  # angoli raccordati, come nel getto vero
    interseca(corpo, estruso("sagoma", list(pianta.exterior.coords)[:-1], -40, zd + 10))

    # Spalle che legano il ponte al cilindro.
    t = [math.radians(a) for a in range(-24, 25, 4)]
    alto = [(math.sin(a) * (re - 0.4), math.cos(a) * (re - 0.4) - rw) for a in t]
    spalle = estruso("spalle", alto + [(48, 13), (31, -4), (-31, -4), (-48, 13)], -15, 0.5)
    fondi(corpo, spalle)
    fondi(corpo, tornito("cilindro", [(0, -lc), (rc - 5, -lc), *arco(rc - 5, -lc + 5, 5, -90, 0), (rc, -28), (rb, -22),
                                      (rb, 0.5), (0, 0.5)], 96))
    fondi(corpo, estruso("costola", rettangolo(-7, 7, -22, 30), -lc - 6, -lc + 8, 2))

    # Guida del perno, col braccio che la collega.
    xg, rg = -q["distanza_guida"], q["diametro_guida"] / 2
    fondi(corpo, cilindro((xg, 0, -5.2 - q["lunghezza_guida"]), (xg, 0, -5.2), rg, 64, 1.5))
    fondi(corpo, estruso("braccio", rettangolo(xg, -20, -2, 13), -34, -5.5))

    # Attacco del tubo e base dello spurgo.
    fondi(corpo, cilindro((-10, 6, -54), (-36, 6, -69), 9))
    fondi(corpo, cilindro((-24, 0, -58), (-24, 28.6, -58), 8))
    come_fusione(corpo, 0.8, 18, 30000)
    return corpo


def lavora(corpo, q, lucido):
    """Lavorazioni: superfici precise, con le quote di catalogo."""
    def taglia(utensile):
        vesti(utensile, lucido)
        sottrai(corpo, utensile)

    rw, gola = q["raggio_asse_pistoncino"], q["apertura_gola"]
    xg, ra = -q["distanza_guida"], q["diametro_cilindro"] / 2
    # Gola: piano del cilindro, interno del ponte e piano delle dita in un colpo solo.
    taglia(posa(tornito("gola", [(60, 0), (q["raggio_interno_ponte"], 0), (q["raggio_interno_ponte"], gola), (60, gola)], 256), (0, -rw, 0)))
    taglia(estruso("finestra", curva([(-20, 12, 1), (20, 12, 1), (20, 60, 1), (-20, 60, 1)]), 1, gola))
    # Scasso tra le due dita, da cui passa l'utensile che alesa il cilindro.
    scasso = [(24 * math.cos(math.radians(a)), 24 * math.sin(math.radians(a)) - 1) for a in range(-20, 201, 10)]
    taglia(estruso("scasso", scasso + [(-27, -60), (27, -60)], gola - 1, gola + 40))
    # Cilindro: cava della guarnizione e sede della cuffia.
    p = q["profondita_cilindro"]
    taglia(tornito("alesaggio", [(0, -p), (ra - 1, -p), (ra, -p + 1), (ra, -13), (ra + 2.4, -13), (ra + 2.4, -9.5), (ra, -9.5),
                                 (ra, -5), (30.5, -5), (30.5, 2), (0, 2)], 128))
    # Guida: foro passante e le due facce.
    z0, z1 = -5.7 - q["lunghezza_guida"], -5.7
    taglia(cilindro((xg, 0, z1), (xg, 0, z1 + 5), 18))
    taglia(cilindro((xg, 0, z0 - 5), (xg, 0, z0), 18))
    taglia(cilindro((xg, 0, z0 - 2), (xg, 0, z1 + 2), q["diametro_sede_guida"] / 2, 64))
    # Attacco tubo M10x1: spianatura, foro filettato e fondo conico.
    d = math.hypot(26, 15)
    ux, uz = -26 / d, -15 / d
    def lungo(s):
        return (-36 + ux * s, 6, -69 + uz * s)
    taglia(cilindro(lungo(-1), lungo(8), 14))
    foro = [(0, -11.6), (3, -11.6)]
    r, passo = q["diametro_filetto_tubo"] / 2, q["passo_filetto_tubo"]
    for i in range(10):  # filetto a gole chiuse: indistinguibile a occhio da un'elica
        foro += [(r - 0.55 * passo, -11 + i * passo), (r, -10.5 + i * passo)]
    taglia(posa(tornito("filetto", foro + [(r - 0.3, -0.8), (r + 0.5, 0), (r + 0.5, 3), (0, 3)], 64), lungo(-1), _verso((ux, 0, uz))))
    taglia(cilindro((-24, 28, -58), (-24, 40, -58), 8.6))
    taglia(cilindro((-24, 16, -58), (-24, 30, -58), 3.6, 32, 0.2))


def _verso(v):
    from mathutils import Vector
    return Vector(v).to_track_quat("Z", "Y")


def forcella(q):
    """Linguetta aperta a +X in cui lavora il perno inferiore."""
    x1 = q["larghezza_totale"] - q["distanza_guida"] - q["diametro_guida"] / 2
    y = 24.0
    f = estruso("forcella", rettangolo(44, x1, y - 6, y + 6), 26, 37, 0.8)
    sottrai(f, estruso("cava", rettangolo(x1 - 9, x1 + 5, y - 2, y + 2), 20, 45))
    return f


def cuffia(z, verso, r_est, r_int, lung):
    """Soffietto in gomma attorno al perno di guida."""
    p = [(r_int, 0), (r_est, 0), (r_est, 3)]
    n = 3
    for i in range(n):
        a = 3 + (lung - 3) * i / n
        b = (lung - 3) / n
        p += [(r_int + 2.0, a + b * 0.35), (r_est - 1.5 - i, a + b * 0.75)]
    o = tornito("cuffia", p + [(r_int + 1.2, lung), (r_int, lung)], 48)
    if verso < 0:
        o.data.transform(__import__("mathutils").Matrix.Diagonal((1, 1, -1, 1)))
        o.data.flip_normals()
    return posa(o, (0, 0, z))


def crea(variante="nuova"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    usata = variante == "usata"
    grana = normale_grana("n_fusione", 0.10, 5)
    fusione = materiale("fusione", (0.13, 0.075, 0.05) if usata else (0.60, 0.60, 0.58), 0.25 if usata else 0.9,
                        0.88 if usata else 0.48, grana)
    lucido = materiale("lavorato", (0.30, 0.27, 0.25) if usata else (0.66, 0.66, 0.67), 1.0, 0.5 if usata else 0.3)
    corpo = getto(q)
    fondi(corpo, forcella(q))
    vesti(corpo, fusione)
    lavora(corpo, q, lucido)
    chiudi(corpo)
    uv_cubica(corpo)

    gomma = materiale("gomma", (0.018, 0.018, 0.018), 0.0, 0.75 if usata else 0.55)
    zinco = materiale("zinco", (0.35, 0.28, 0.22) if usata else (0.72, 0.71, 0.66), 1.0, 0.55 if usata else 0.3)
    ra, xg = q["diametro_cilindro"] / 2, -q["distanza_guida"]
    parapolvere = tornito("parapolvere", [(ra + 0.05, -4.9), (30.4, -4.9), (30.4, 0.4), (29.2, 1.2), (28, 0.3), (26.8, 1.2),
                                          (25.6, 0.3), (ra + 0.6, 1.0), (ra + 0.05, 0.4)], 96)
    tenuta = tornito("tenuta", [(ra + 0.05, -12.9), (ra + 2.3, -12.9), (ra + 2.3, -9.6), (ra + 0.05, -9.6)], 96)
    z0, z1 = -5.7 - q["lunghezza_guida"], -5.7
    c1, c2 = cuffia(z1 + 0.05, 1, 13.5, 6.05, 13), cuffia(z0 - 0.05, -1, 14.5, 6.05, 11)
    for c in (c1, c2):
        posa(c, (xg, 0, 0))
    gomme = [parapolvere, tenuta, c1, c2]
    # Vite di spurgo: gambo, esagono, ogiva forata. Cappuccio di gomma infilato sopra.
    spurgo = tornito("spurgo", [(0, 0), (3.5, 0), (3.5, 13), (3.0, 14.5), (3.0, 21), (2.4, 21.6), (3.2, 23), (2.2, 26), (1.1, 26), (1.1, 6), (0, 6)], 32)
    fondi(spurgo, tornito("esagono", [(2.0, 13), (5.0, 13), (5.77, 13.6), (5.77, 17.4), (5.0, 18), (2.0, 18)], 6))
    posa(spurgo, (-24, 16.3, -58), _verso((0, 1, 0)))
    for g in gomme:
        vesti(g, gomma)
    vesti(spurgo, zinco)
    ogg = unisci([corpo, *gomme, spurgo], ID)
    rifinisci(ogg, 40)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
