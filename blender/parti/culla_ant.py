"""Tratto della culla a cui si fissa il braccio. Origine: asse della boccola anteriore. -X = alto, +Y = avanti, +Z = ruota."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, cilindro, fondi, materiale, posa, rifinisci, sottrai, vesti  # noqa: E402
from minuteria import FASE, esagono, fascia, femmina, genera, quote  # noqa: E402
from mathutils import Euler, Matrix  # noqa: E402
from shapely.geometry import Point, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ID = "culla_ant"
RETRO = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0))).to_quaternion()  # asse del tornito verso +Y


def crea(variante="nuova"):
    q = quote(ID)
    m, s = q["luce"] / 2, q["spessore"]
    ogg = fascia(box(-22, -118, 22, -70), "y", -q["interasse"] - m - s - 14, m + s + 14, 2.0)
    lama = unary_union([Point(0, 0).buffer(22, 24), box(-22, -80, 22, -60)]).convex_hull
    for y, id_bullone, testa in ((0, "bullone_braccio_ant", 1), (-q["interasse"], "bullone_braccio_ant_post", -1)):
        b = quote(id_bullone)
        for lato in (-1, 1):
            a = y + lato * m
            fondi(ogg, fascia(lama, "y", min(a, a + lato * s), max(a, a + lato * s)))
        # Dado saldato sulla piastra opposta alla testa del bullone.
        d, p = b["diametro_filetto"], b["passo_filetto"]
        dado = posa(esagono(d * 1.55, m + s - 0.6, m + s + d * 0.85), (0, y, 0), RETRO if testa < 0 else Euler((1.5707963, 0, 0)))
        fondi(ogg, dado)
        sottrai(ogg, cilindro((0, y + testa * (m - 4), 0), (0, y + testa * (m + s + 12), 0), d / 2 + 0.2, 48, 0.1))
        # Creste del bullone viste dal centro della boccola, lungo il verso del gambo.
        cresta = b["lunghezza"] - FASE - (m + s)
        sottrai(ogg, posa(femmina(d / 2, p, m - 4, m + s + 20, cresta), (0, y, 0), RETRO if testa < 0 else Euler((1.5707963, 0, 0))))
    vesti(ogg, materiale("vernice_scocca", (0.62, 0.20, 0.03), 0.0, 0.35))
    chiudi(ogg)
    rifinisci(ogg, 30)
    return ogg


if __name__ == "__main__":
    genera(ID, crea)
