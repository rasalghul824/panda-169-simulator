"""Carter di plastica della cinghia, fissato con tre viti M6. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import DX, LineString, P, PLASTICA, Point, Polygon, R_TENDITORE, TENDITORE, VITI_CARTER, cil, fetta, fondi, meno, percorso, pezzo, sottrai  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "carter_distribuzione"


def crea(variante="nuovo"):
    q = quote(ID)
    y1, s = 192.2 + q["profondita"], q["spessore"]
    fuori = Polygon([(u + a * 9, z + c * 9) for u, z, a, c in percorso(passo=2.0)]).buffer(0).union(Point(170, TENDITORE.z).buffer(R_TENDITORE + 5)).buffer(6).buffer(-6)
    orecchio = LineString([(60, 20), (60, 45)]).buffer(10)
    pieno = fuori.buffer(s).union(orecchio)
    o = fetta(pieno, 192.2, y1, 0.8)
    meno(o, [fetta(fuori, 180, y1 - s, 0)])
    # Fuori dal percorso della cinghia l'orecchio e' una mensola con la vite; dentro, colonnette che arrivano al motore.
    meno(o, [fetta(orecchio.difference(fuori.buffer(s)), 199, 240, 0)])
    base_ = (175.05, 168.05, 168.05)
    for (u, z, y), giu in zip(VITI_CARTER, base_):
        if u != 60.0:
            fondi(o, cil(P(u, 0, z), DX, giu, y1 - s / 2, 9.5, 32, 0.2))
        else:
            fondi(o, cil(P(u, 0, z), DX, giu, 197, 9.5, 32, 0.2))
    meno(o, [cil(P(u, 0, z), DX, y, 240, 7.6, 32, 0.1) for u, z, y in VITI_CARTER] + [cil(P(u, 0, z), DX, 160, 240, 3.2, 24, 0.1) for u, z, y in VITI_CARTER])
    meno(o, [cil((0, 0, 0), DX, 200, 240, 36, 64, 0.1), cil(P(170, 0, TENDITORE.z), DX, 200, 240, 12, 48, 0.1)])
    if variante != "nuovo":
        sottrai(o, fetta(Polygon([(150, -140), (190, -90), (205, -62), (232, -80), (262, -60), (285, -95), (300, -150)]), 180, 240, 0))
    return pezzo(ID, [(o, "plastica", PLASTICA)])


if __name__ == "__main__":
    genera(ID, crea)
