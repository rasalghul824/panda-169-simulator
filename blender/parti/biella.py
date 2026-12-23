"""Biella con cappello. Origine al centro della testa, piede verso l'alto."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, DX, GIU, P, Point, Polygon, SEDE_VITE_BIELLA, SEMICORPO, box, cil, fetta, filettato, fondi, meno, passante, pezzo, scatola, sottrai, unary_union  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "biella"


def crea(variante="nuova"):
    q = quote(ID)
    i, rt, rp, st, sp = q["interasse"], q["diametro_testa"] / 2, q["diametro_piede"] / 2, q["larghezza_testa"] / 2, q["larghezza_piede"] / 2
    testa = unary_union([Point(0, 0).buffer(29, 48), box(-21, -33, 23.5, 33)]).difference(box(-40, 21, -21, 40)).difference(box(-40, -40, -21, -21))
    fusto = Polygon([(18, -16), (45, -10.5), (i - 8, -8), (i - 8, 8), (45, 10.5), (18, 16)])
    o = fetta(testa.buffer(-1.5).buffer(1.5), -st, st, 0.8)
    fondi(o, fetta(fusto, -7.5, 7.5, 1.0))
    fondi(o, fetta(Point(i, 0).buffer(13.5, 48), -sp, sp, 0.8))
    incavo = Polygon([(36, -7), (i - 20, -4.8), (i - 20, 4.8), (36, 7)]).buffer(-1.5).buffer(1.5)
    meno(o, [fetta(incavo, 2.6, 20, 0), fetta(incavo, -20, -2.6, 0), cil(P(i, 0, 0), DX, -20, 20, rp, 64, 0.1)])
    foro = lambda: cil((0, 0, 0), DX, -30, 30, rt, 96, 0.1)  # noqa: E731
    cappello = fetta(testa.buffer(-1.5).buffer(1.5), -st, st, 0.8)
    meno(o, [scatola(-60, 0, -40, 40, -60, 60, 0), foro()])
    meno(cappello, [scatola(0, 60, -40, 40, -60, 60, 0), foro()])
    for z in (-SEMICORPO, SEMICORPO):
        sottrai(o, filettato("vite_biella", P(SEDE_VITE_BIELLA, 0, z), GIU, 19, 46, 3))
        sottrai(cappello, passante(P(SEDE_VITE_BIELLA, 0, z), GIU, 4.1, -20, 30))
    if variante != "nuova":
        for v in o.data.vertices:
            if v.co.x < -0.03:
                v.co.y += 0.005 * ((-v.co.x * 1000 - 30) / (i - 30)) ** 2
    return pezzo(ID, [(o, "corpo", ACCIAIO_SCURO), (cappello, "cappello", ACCIAIO_SCURO)])


if __name__ == "__main__":
    genera(ID, crea)
