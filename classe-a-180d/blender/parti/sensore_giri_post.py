"""Sensore giri della ruota posteriore (ponte torcente), senza cavo. z=0 = faccia della flangia che appoggia sulla torretta del mozzo, punta verso -Z, spina verso +Z.

+X = orecchia della vite. Forma da due foto (docs/FONTI.md, hella_giri_post).
"""
import sys
from pathlib import Path

from shapely.geometry import Point, box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import chiudi, cilindro, estruso, fondi, materiale, rettangolo, rifinisci, sottrai, tornito, unisci, vesti  # noqa: E402
from mathutils import Matrix  # noqa: E402

ID = "sensore_giri_post"
TENUTA = -6.3  # z dell'anello arancio


def lastra(area, z0, z1, smusso=0.0):
    return estruso("lastra", list(area.exterior.coords)[:-1], z0, z1, smusso)


def crea(variante="nuovo"):
    q = M.quote(ID)
    n, r, sf, dv = q["sonda"], q["diametro_sonda"] / 2, q["spessore_flangia"], q["distanza_vite"]
    alto, brutto = q["lunghezza_totale"] - n, variante == "ossidato"
    basso, orecchia = 8.8, q["larghezza"] - dv - 8.8
    # gambo: grosso alla tenuta, poi magro, testa quadra in punta
    corpo = tornito("gambo", [(0, -12.5), (3.7, -12.5), (3.7, -9.6), (4.6, -9.2), (4.6, TENUTA - 1.3), (r - 1.3, TENUTA - 1.2), (r - 1.3, TENUTA + 1.2), (r, TENUTA + 1.3), (r, 0.5), (0, 0.5)], 48)
    for a in (box(-1, -4.8, 1, 4.8), box(-4.8, -1, 4.8, 1)):
        fondi(corpo, lastra(a, -11.0, TENUTA - 2.0, 0.2))
    fondi(corpo, lastra(box(-3.4, -3.4, 3.4, 3.4), -n, -n + 7.0, 0.35))
    for s in (-1, 1):  # smusso a farfalla sui due fianchi della punta
        t = estruso("farfalla", [(-2.9, 8.4), (0, 1.75), (2.9, 8.4)], -1.0, 1.0)
        t.data.transform(Matrix.Translation((0, s * 0.0039, -(n - 7.2) * 0.001)) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))))
        sottrai(corpo, t)
    flangia = unary_union([Point(0, 0).buffer(basso, 48), Point(dv, 0).buffer(orecchia, 48)]).convex_hull
    flangia = flangia.union(box(-3.5, -q["altezza"] / 2, 5.5, q["altezza"] / 2)).buffer(3, 16).buffer(-6, 16).buffer(3, 16)
    flangia = flangia.union(Point(0, 0).buffer(basso, 48)).union(Point(dv, 0).buffer(orecchia, 48))
    fondi(corpo, lastra(flangia, 0, sf, 0.5))
    ovale = unary_union([Point(0, -1.7).buffer(4.4, 32), Point(0, 1.7).buffer(4.4, 32)]).convex_hull  # largo di traverso all'orecchia
    fondi(corpo, tornito("collo", [(0, sf - 1), (5.2, sf - 1), (5.2, sf + 5.2), (0, sf + 5.2)], 48))
    fondi(corpo, lastra(ovale.buffer(1.5), sf + 4.8, sf + 6.2, 0.2))
    fondi(corpo, lastra(ovale, sf + 5.5, alto, 0.4))
    for s in (-1, 1):  # denti della spina, sopra e sotto
        fondi(corpo, lastra(box(min(s * 4, s * 5.5), -1.4, max(s * 4, s * 5.5), 1.4), alto - 5.5, alto - 2.2, 0.3))
    sottrai(corpo, lastra(ovale.buffer(-1.15), alto - 9, alto + 3))
    sottrai(corpo, cilindro((dv, 0, -3), (dv, 0, sf + 3), 4.3, 40, 0.1))
    boccola = tornito("boccola", [(3.2, 0.02), (4.25, 0.02), (4.25, sf - 0.02), (3.2, sf - 0.02)], 40)
    boccola.data.transform(Matrix.Translation((dv * 0.001, 0, 0)))
    anello = tornito("anello", [(r - 1.25, TENUTA - 0.9), (r - 0.1, TENUTA - 1.1), (r + 0.45, TENUTA), (r - 0.1, TENUTA + 1.1), (r - 1.25, TENUTA + 0.9)], 48)
    pezzi = [(corpo, materiale("plastica", (0.028, 0.028, 0.03) if not brutto else (0.13, 0.115, 0.10), 0, 0.5 if not brutto else 0.95)),
             (boccola, materiale("zinco", *M.ZINCO)), (anello, materiale("tenuta", (0.85, 0.38, 0.03), 0, 0.5))]
    ottone = materiale("contatti", (0.75, 0.70, 0.55), 1.0, 0.3)
    verde = materiale("ossido", (0.30, 0.58, 0.48), 0, 0.95) if brutto else None
    for y in (-1.9, 1.9):
        pezzi.append((estruso("contatto", rettangolo(-0.8, 0.8, y - 0.4, y + 0.4), alto - 9.4, alto - 2.5), ottone))
        if brutto:  # verde attorno ai contatti: e' entrata acqua
            crosta = tornito("ossido", [(0, alto - 9.3), (1.6, alto - 9.3), (1.7, alto - 7.8), (1.3, alto - 6.6), (1.45, alto - 5.0), (1.1, alto - 3.2), (0, alto - 2.2)], 11)
            crosta.data.transform(Matrix.Translation((0, y * 0.001, 0)))
            sottrai(crosta, estruso("posto", rettangolo(-0.81, 0.81, y - 0.41, y + 0.41), alto - 12, alto))
            pezzi.append((crosta, verde))
    for o, m in pezzi:
        vesti(o, m)
        chiudi(o)
    ogg = unisci([o for o, _ in pezzi], ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
