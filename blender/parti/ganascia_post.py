"""Ganascia posteriore, quella davanti. L'altra e' la stessa, girata di mezzo giro attorno alla verticale a z = MEZZO.

Origine: asse ruota, faccia del mozzo su cui appoggia il tamburo. +Z = ruota, -X = alto, +Y = avanti.
"""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import carica, chiudi, cilindro, estruso, fondi, grana, materiale, rifinisci, ruggine, sottrai, unisci, uv_cubica, vesti  # noqa: E402
from minuteria import genera, quote  # noqa: E402
from shapely.geometry import Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ID = "ganascia_post"
MEZZO = -28.0         # piano di mezzo della ganascia
ALTO, BASSO = 38.0, 14.05  # facce contro pistoncino e appoggio
PUNTONE = 43.0        # altezza del puntone sopra l'asse
TACCA = 48.0          # fondo della tacca del puntone
FERMO = 72.0
MOLLE = ((46.0, 60.0), (-50.0, 47.0))  # (altezza, avanti) dei fori delle molle
PERNO_LEVA = (54.0, 51.0)


def settore(r0, r1, a0, a1):
    """Corona nel piano (x, y): angoli in gradi dal davanti verso l'alto."""
    arco = [math.radians(a0 + (a1 - a0) * i / 60) for i in range(61)]
    return Polygon([(-r1 * math.sin(a), r1 * math.cos(a)) for a in arco] + [(-r0 * math.sin(a), r0 * math.cos(a)) for a in reversed(arco)])


def crea(variante="nuova"):
    q = quote(ID)
    g = carica(ID)["varianti"][variante]["misura"]
    r1 = q["diametro_tamburo"] / 2 - q["gioco"] - q["spessore_nuovo"]
    r0, z0, z1 = r1 - q["spessore_suola"], MEZZO - q["larghezza"] / 2, MEZZO + q["larghezza"] / 2
    arco = q["arco_guarnizione"] / 2
    suola = estruso("suola", list(settore(r0, r1, -arco - 2, arco + 2).exterior.coords)[:-1], z0, z1, 0.4)
    anima = unary_union([settore(r0 - q["altezza_anima"] + 0.5, r0 + 0.6, -68, 58), Polygon([(-74, 36), (-74, 48), (-55, 66), (-46, 58), (-57, 36)]), Polygon([(76, 12), (76, 30), (62, 52), (54, 40), (57, 12)])])
    anima = anima.buffer(2).buffer(-4).buffer(2)
    anima = anima.intersection(Point(0, 0).buffer(r1 - 0.3, 96)).difference(unary_union([box(-90, 0, -49, ALTO), box(54, 0, 90, BASSO), box(-PUNTONE - 4.2, 0, -PUNTONE + 4.2, TACCA)]))
    anima = max(getattr(anima, "geoms", [anima]), key=lambda a: a.area).simplify(0.03)
    lama = estruso("anima", list(anima.exterior.coords)[:-1], MEZZO - q["spessore_anima"] / 2, MEZZO + q["spessore_anima"] / 2, 0.3)
    for u, y, d in ((0, FERMO, 7), *[(*m, 4.6) for m in MOLLE], (*PERNO_LEVA, 8)):
        sottrai(lama, cilindro((-u, y, -50), (-u, y, 0), d / 2, 32, 0.1))
    fondi(suola, lama)
    vecchia = variante == "usurata"
    uv_cubica(suola, 30)
    vesti(suola, materiale("vernice", (0.10, 0.105, 0.115), 0.2, 0.45) if not vecchia else materiale("vernice", (0.2, 0.12, 0.08), 0.2, 0.9, immagine=ruggine("t_ganascia", (0.06, 0.055, 0.05), (0.33, 0.17, 0.10), 0.5, 411)))
    pezzi = [suola]
    guarn = estruso("guarnizione", list(settore(r1 + 0.05, r1 + g, -arco, arco).exterior.coords)[:-1], z0, z1, 0.0 if vecchia else 0.4)
    uv_cubica(guarn, 25)
    vesti(guarn, materiale("attrito", (0.2, 0.19, 0.18), 0.0, 0.6 if vecchia else 0.95, immagine=grana("t_attrito_post", (0.13, 0.12, 0.11) if vecchia else (0.24, 0.23, 0.21), 0.25, 412)))
    pezzi.append(guarn)
    for o in pezzi:
        chiudi(o)
    ogg = unisci(pezzi, ID)
    rifinisci(ogg, 35)
    return ogg

if __name__ == "__main__":
    genera(ID, crea)
