"""Puntone con registro tra le due ganasce: spinge quella davanti quando si tira il freno a mano.

Origine: asse ruota, faccia del mozzo su cui appoggia il tamburo. +Z = ruota, -X = alto, +Y = avanti.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, cilindro, estruso, fondi, materiale, posa, rettangolo, rifinisci, ruggine, unisci, uv_cubica, vesti  # noqa: E402
from minuteria import ZINCO, genera, quote  # noqa: E402
from mathutils import Matrix  # noqa: E402

ID = "registro_post"
U, Z = 43.0, -28.0


def crea(variante="nuovo"):
    q = quote(ID)
    m, rr, n = q["lunghezza"] / 2 - 0.15, q["diametro_rotella"] / 2, int(q["denti"])
    # Dietro: tubo con testa piatta, che appoggia insieme sulla leva e sulla ganascia. Davanti: vite con lama.
    tubo = cilindro((-U, -m + 12, Z), (-U, 4, Z), 5, 40, 0.5)
    fondi(tubo, posa(estruso("testa", rettangolo(-3.8, 3.8, -m, -m + 14), -36, -26, 0.4), (-U, 0, 0)))
    vite = cilindro((-U, 4.05, Z), (-U, m - 6, Z), q["diametro_filetto"] / 2, 40, 0.3)
    fondi(vite, posa(estruso("lama", rettangolo(-3.8, 3.8, m - 9, m), Z - 2, Z + 2, 0.4), (-U, 0, 0)))
    ruota = [((rr - (0.9 if i % 2 else 0)) * math.cos(math.pi * i / n), (rr - (0.9 if i % 2 else 0)) * math.sin(math.pi * i / n)) for i in range(2 * n)]
    stella = estruso("rotella", ruota, 6, 11)
    stella.data.transform(Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0))).to_4x4())
    fondi(vite, posa(stella, (-U, 0, Z)))
    if variante == "nuovo":
        a, b = materiale("zinco", *ZINCO), materiale("acciaio", (0.55, 0.55, 0.56), 1.0, 0.35)
    else:
        for o in (tubo, vite):
            uv_cubica(o, 20)
        t = ruggine("t_registro", (0.40, 0.36, 0.32), (0.34, 0.18, 0.10), 0.75, 431)
        a, b = materiale("zinco", (0.4, 0.3, 0.2), 0.3, 0.9, immagine=t), materiale("acciaio", (0.4, 0.3, 0.2), 0.3, 0.9, immagine=t)
    for o, mat in ((tubo, a), (vite, b)):
        vesti(o, mat)
        chiudi(o)
    ogg = unisci([tubo, vite], ID)
    rifinisci(ogg, 35)
    return ogg

if __name__ == "__main__":
    genera(ID, crea)
