"""Altoparlante della porta destra davanti: cestello con tre orecchie, magnete, cono. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import A, ALTOPARLANTE, AV, FLANGIA_ALT, PORTA, SX, box, finito, fondi, foro, genera, meno, nella_porta, quote, ritaglio, viti_altoparlante  # noqa: E402
from superfici import Fianco  # noqa: E402
from auto import asta, giro  # noqa: E402
from elettrico import terna_porta, tondo  # noqa: E402
from shapely.geometry import Point  # noqa: E402

ID = "altoparlante"


Z, SU_C = ALTOPARLANTE
CENTRO = A(SU_C, nella_porta(SU_C, Z), Z)
SPINA = A(SU_C, nella_porta(SU_C, Z) + 13.0, Z - 84.0)      # la spina guarda avanti


def crea(variante="buono"):
    q = quote(ID)
    r, h = q["diametro"] / 2, q["profondita"]
    g = lambda p, n=64: giro(p, CENTRO, SX, n)               # u = verso l'abitacolo, 0 = faccia della lamiera  # noqa: E731
    cestello = g([(r - 4, 1.0), (r - 4, -6.5), (42, -25.5), (20, -25.5), (20, -27), (43, -27), (r, -8), (r, 1.0)])
    forma = Point(Z, SU_C).buffer(r + 13.0, 48)
    for v in viti_altoparlante():
        forma = forma.union(Point(v.z, -v.x).buffer(9.0)).union(Point(v.z, -v.x).buffer(14.0).intersection(Point(Z, SU_C).buffer(r + 16.0)))
    flangia = ritaglio(Fianco, forma, PORTA + 0.05, PORTA + FLANGIA_ALT)
    meno(flangia, [asta(CENTRO - SX * 9.0, CENTRO + SX * 9.0, r - 3.9, 64, 0)])
    fondi(cestello, flangia)
    meno(cestello, [foro(v, SX, 2.8, 6) for v in viti_altoparlante()])
    t = terna_porta(SPINA, AV)
    fondi(cestello, t.lastra(tondo(7.1, 5.1, 1.2, 3), -17.0, 0, 0.3))
    magnete = g([(0, -27.2), (38, -27.2), (38, -h), (0, -h)])
    cono = g([(0, -20), (24, -20), (66, -1.2), (r - 4.2, -0.8), (r - 4.2, 1.6), (72, 3.2), (66, 0.6), (23.4, -18.6), (0, -18.6)])
    if variante != "buono":                                  # strappo lungo il bordo
        meno(cono, [Fianco.lastra(PORTA - 40.0, PORTA + 20.0, box(Z + 20.0, SU_C + 38.0, Z + 60.0, SU_C + 40.5))])
    return finito(ID, [(cestello, "cestello", ((0.05, 0.05, 0.055), 0.6, 0.5)), (magnete, "magnete", ((0.10, 0.10, 0.11), 0.4, 0.6)), (cono, "cono", ((0.035, 0.035, 0.037), 0.0, 0.85))])


if __name__ == "__main__":
    genera(ID, crea)
