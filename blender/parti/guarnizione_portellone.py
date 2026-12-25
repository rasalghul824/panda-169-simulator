"""Guarnizione del vano del portellone: un anello solo, bulbo e base. Resta sulla scocca. In sede. Sezione semplificata."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import portellone_comune as T  # noqa: E402
from mathutils import Matrix  # noqa: E402
from shapely.geometry import box as rett  # noqa: E402
from auto import asta  # noqa: E402
from porte import APERTURA_PORTELLONE, PERNO_PORTELLONE, Dietro, M, contorno_portellone, finito, fondi, genera, meno, quote, ritaglio, scatola  # noqa: E402

ID = "guarnizione_portellone"


def crea(variante="buona"):
    q = quote(ID)
    c = contorno_portellone()
    a, b = c.buffer(-2.0), c.buffer(-2.0 - q["larghezza"])
    o = ritaglio(Dietro, a, 13.3, 13.3 + q["altezza"])
    fondi(o, ritaglio(Dietro, c.buffer(4.0), 17.0, 18.6))
    b = b.union(c.buffer(-2.0 - q["larghezza_alto"]).intersection(rett(-500.0, 1150.0, 500.0, 1300.0)))
    meno(o, [Dietro.prisma(b)])
    # Alle cerniere gira davanti: il perno e l'ala mobile si muovono dove passerebbe lei.
    for k in (-1, 1):
        y = M + k * T.D_CERNIERA
        meno(o, [scatola(1190.0, 1240.0, y - 45.0, y + 45.0, 2655.0, 2700.0, 0)])
        fondi(o, scatola(1212.5, 1221.5, y - 54.0, y + 54.0, 2638.5, 2647.5, 2.0))
        for v in (-1, 1):
            fondi(o, scatola(1212.0, 1220.8, y + v * 49.6 - 4.4, y + v * 49.6 + 4.4, 2639.0, 2669.0, 2.0))
    # Dove il cilindro della molla a gas la sfiora, a portellone aperto.
    r = quote("molla_gas_portellone")["diametro_cilindro"] / 2 + 0.5
    for k in (0.7, 0.8, 0.9, 1.0):
        p = Matrix.Rotation(-math.radians(APERTURA_PORTELLONE * k), 3, "Y") @ (T.ATTACCO_P - PERNO_PORTELLONE) + PERNO_PORTELLONE
        for v in (-1, 1):
            meno(o, [asta(*[type(p)((e.x, M + v * (e.y - M), e.z)) for e in (p, T.ATTACCO_S)], r, 40, 0)])
    if variante != "buona":                         # tagliata in basso
        meno(o, [scatola(560.0, 640.0, M + 210.0, M + 236.0, 2700.0, 2850.0, 0)])
    return finito(ID, [(o, "gomma", ((0.03, 0.03, 0.032), 0.0, 0.95))])

if __name__ == "__main__":
    genera(ID, crea)
