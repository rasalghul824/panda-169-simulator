"""Coppiglia a R. Il ramo diritto passa nel foro del perno, quello ondulato lo abbraccia da fuori.

Origine: centro del foro del perno. Giace nel piano XY, il ramo diritto e' lungo Y.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comune import carica, esporta, filo, materiale, rifinisci, scena_vuota, vesti  # noqa: E402

ID = "coppiglia_pinza_ant"


def crea(variante="nuova"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    r = q["diametro_filo"] / 2
    fuori = 1.9 + r + 0.05  # l'ondulazione gira attorno al perno da 3,8 mm
    cima = q["lunghezza"] - 5 - 2.6 - r
    p = [(0, -5 + i) for i in range(int(cima + 5))] + [(0, cima)]
    ro = 2.6
    p += [(ro + ro * math.cos(math.radians(a)), cima + ro * math.sin(math.radians(a))) for a in range(165, -31, -15)]
    x0, y0 = p[-1]
    onda = [(4.6, cima - 3.5), (3.2, cima - 6.5), (2.4, 5.6), (2.1, 3.6), (fuori + 0.05, 1.4), (fuori + 0.25, 0), (fuori + 0.05, -1.4), (2.6, -3.0), (3.6, -4.6)]
    punti = [(x0, y0)] + onda
    for i in range(len(punti) - 1):  # raccordo morbido
        a, b, c, d = punti[max(i - 1, 0)], punti[i], punti[i + 1], punti[min(i + 2, len(punti) - 1)]
        for k in range(1, 7):
            t = k / 6
            p.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                  + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    ogg = filo(ID, p, r)
    vesti(ogg, materiale("acciaio", (0.55, 0.55, 0.56), 1.0, 0.3))
    rifinisci(ogg)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
