"""Meta' destra della barra stabilizzatrice. Origine: asse della barra, all'altezza dell'occhio. -X = alto, +Y = avanti, +Z = ruota."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, cilindro, estruso, filo, fondi, materiale, rettangolo, rifinisci, sottrai, tornito, unisci, vesti  # noqa: E402
from minuteria import ZINCO, genera, quote  # noqa: E402
from mathutils import Matrix  # noqa: E402
from shapely.geometry import Point  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ID = "barra_stabilizzatrice_ant"
MEZZERIA = -500.0  # taglio al centro dell'auto
GOMMINO = -190.0
CURVA = 45.0


def crea(variante="nuova"):
    q = quote(ID)
    r, b, s = q["diametro"] / 2, q["braccio"], q["spessore_occhio"]
    # Linea nel piano (y, z): dal centro auto alla curva, poi in dietro fino all'occhio.
    linea = [(0, MEZZERIA), (0, MEZZERIA / 2), (0, -CURVA)]
    linea += [(-CURVA + CURVA * math.cos(a), -CURVA + CURVA * math.sin(a)) for a in (math.pi / 2 * i / 10 for i in range(1, 11))]
    linea += [(-b + 24, 0)]
    barra = filo("barra", linea, r, 32)
    # Occhio schiacciato: piastra con il foro lungo Z: il perno della bielletta e' perpendicolare al braccetto.
    forma = unary_union([Point(0, -b).buffer(15, 24), Point(0, -b + 26).buffer(r, 24)]).convex_hull
    occhio = estruso("occhio", list(forma.exterior.coords)[:-1], -s / 2, s / 2, 0.8)
    piega = Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))).to_4x4()
    barra.data.transform(piega)
    fondi(barra, occhio)
    nero = materiale("vernice", (0.02, 0.02, 0.022), 0, 0.35)
    vesti(barra, nero)
    foro = cilindro((0, -b, -20), (0, -b, 20), q["diametro_foro"] / 2, 48, 0.1)
    vesti(foro, nero)
    sottrai(barra, foro)
    chiudi(barra)
    gomma = tornito("gommino", [(r + 0.05, GOMMINO - 20), (r + 9, GOMMINO - 20), (r + 9, GOMMINO + 20), (r + 0.05, GOMMINO + 20)], 48)
    vesti(gomma, materiale("gomma", (0.025, 0.025, 0.027), 0, 0.7))
    cavallotto = tornito("cavallotto", [(r + 9.05, GOMMINO - 14), (r + 11.5, GOMMINO - 14), (r + 11.5, GOMMINO + 14), (r + 9.05, GOMMINO + 14)], 48)
    fondi(cavallotto, estruso("ali", rettangolo(r + 9.3, r + 12, -38, 38), GOMMINO - 14, GOMMINO + 14, 0.4))
    vesti(cavallotto, materiale("zinco", *ZINCO))
    for o in (gomma, cavallotto):
        chiudi(o)
    ogg = unisci([barra, gomma, cavallotto], ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    genera(ID, crea)
