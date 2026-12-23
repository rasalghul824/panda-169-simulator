"""Disco della frizione: guarnizioni, parastrappi a molle, mozzo scanalato. In sede tra volano e spingidisco. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import ACCIAIO_SCURO, G, LAVORATO, P, PRIMARIO, VOLANO, cil, genera, math, meno, pezzo, quote, scanala, sottrai, unisci  # noqa: E402

ID = "disco_frizione"


def taglio(gradi, r0, r1, mezzo, s0, s1):
    """Scasso radiale largo 2 * mezzo."""
    from cambio import L, Polygon
    a = math.radians(gradi)
    e, t = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    return L(Polygon([(e[0] * r + t[0] * k, e[1] * r + t[1] * k) for r, k in ((r0, -mezzo), (r1, -mezzo), (r1, mezzo), (r0, mezzo))]), s0, s1, 0)


def spira(p, t, d):
    from cambio import giro
    return giro([(4.2, d - 0.7), (7, d - 0.7), (7, d + 0.7), (4.2, d + 0.7)], p, t, 24)


def crea(variante="nuovo"):
    from comune import carica
    q = quote(ID)
    r, ri, n = q["diametro"] / 2, q["diametro_interno"] / 2, int(q["molle_parastrappi"])
    spesso, mezzo = carica(ID)["varianti"][variante]["spessore"], VOLANO + q["spessore_nuovo"] / 2
    # Guarnizioni con le scanalature radiali che buttano fuori la polvere.
    guarnizioni = []
    for v in (-1, 1):
        a, c = sorted((mezzo + v * 0.8, mezzo + v * (spesso / 2 - 0.03)))
        g = G(PRIMARIO, [(ri, a), (r, a), (r, c), (ri, c)], 128)
        fondo = c - 1.2 if v > 0 else a - 5
        for k in range(18):
            if spesso > 5.6:
                sottrai(g, taglio(20 * k, ri - 2, r + 2, 1.0, fondo, fondo + 6.2))
        guarnizioni.append(g)
    lamina = G(PRIMARIO, [(20, mezzo - 3.2), (55, mezzo - 3.2), (55, mezzo - 0.77), (r - 2, mezzo - 0.77), (r - 2, mezzo + 0.77), (55, mezzo + 0.77), (55, mezzo + 3.2), (20, mezzo + 3.2)], 96)
    for k in range(n):
        sottrai(lamina, taglio(360 / n * k + 45, 37.5, 50.5, 11.5, mezzo - 8, mezzo + 8))
    molle = []
    for k in range(n):
        a = math.radians(360 / n * k + 45)
        p, t = P(44 * math.cos(a), -mezzo, 44 * math.sin(a)), P(-math.sin(a), 0, math.cos(a))
        o = cil(p, t, -11.2, 11.2, 5.1, 24, 0.6)
        for j in range(6):
            meno(o, [spira(p, t, -9.3 + j * 3.7)])
        molle.append(o)
    mozzo = G(PRIMARIO, [(5, 201.0), (13.5, 201.0), (13.5, mezzo - 1), (19.95, mezzo - 1), (19.95, mezzo + 1), (13.5, mezzo + 1), (13.5, 226), (5, 226)], 64)
    scanala(mozzo, int(q["denti"]), q["profilo_esterno"] / 2, q["profilo_interno"] / 2, PRIMARIO, 198, 229, 0.05)
    attrito = ((0.10, 0.085, 0.07), 0.0, 0.9) if variante == "nuovo" else ((0.055, 0.05, 0.05), 0.1, 0.35)
    return pezzo(ID, [(unisci(guarnizioni, "g"), "attrito", attrito), (lamina, "lamiera", ACCIAIO_SCURO), (unisci(molle, "m"), "molle", ((0.10, 0.16, 0.30), 0.6, 0.4)), (mozzo, "mozzo", LAVORATO)])


if __name__ == "__main__":
    genera(ID, crea)
