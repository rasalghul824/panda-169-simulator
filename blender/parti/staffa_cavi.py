"""Staffa sulla scatola del cambio: tre appoggi per le guaine e le orecchie del rinvio di selezione. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from minuteria import ZINCO  # noqa: E402
from cambio import COLLO_CAPO, COMANDO, DX, FINE_GUAINA, OCCHIO, P, PERNO_RINVIO, PIASTRA_CAVI, Point, SFERA_INNESTO, SFERA_SELEZIONE, SU, VITI_STAFFA, box, cil, fetta, fondi, genera, meno, passante, parete, pezzo, piastra_su, quote, unary_union  # noqa: E402

ID = "staffa_cavi"


def crea(variante="nuova"):
    u0, u1 = PIASTRA_CAVI
    zc, sc = COMANDO
    fondo = FINE_GUAINA["innesto"] + COLLO_CAPO[0] + 3.1
    corpo = unary_union([Point(z, s).buffer(11, 24) for z, s in VITI_STAFFA] + [box(zc - 20, sc - 20, zc + 20, sc + 20)]).convex_hull
    zf = FINE_GUAINA["frizione"] + COLLO_CAPO[0] + 3.1
    lingua = box(zc, SFERA_INNESTO[1] - 14, fondo, SFERA_SELEZIONE[1] + 16).union(box(zc + 10, OCCHIO[1] - 14, zf, SFERA_INNESTO[1]))
    o = piastra_su(unary_union([corpo, lingua]).buffer(-4).buffer(8).buffer(-4).simplify(0.05), u0, u1, 0.5)
    # Linguette dritte con la gola aperta in alto; un bordo piegato irrigidisce la mensola.
    for (u, s, _), n in ((OCCHIO, "frizione"), (SFERA_INNESTO, "innesto"), (SFERA_SELEZIONE, "selezione")):
        z = FINE_GUAINA[n] + COLLO_CAPO[0] + 0.1
        gola = box(-s - 5.6, u, -s + 5.6, u + 40).union(Point(-s, u).buffer(5.6, 24))
        fondi(o, parete(box(-s - 13, u0 + 0.5, -s + 13, u + 7).difference(gola), z, z + 3.0, 0.3))
    ss = SFERA_SELEZIONE[1] + 13
    fondi(o, fetta(box(u0 + 0.5, zc + 24, u0 + 17, fondo - 0.5), -ss - 3, -ss, 0.4))
    # Orecchie del perno del rinvio.
    up, zp = PERNO_RINVIO
    for a in (sc - 27, sc + 22):
        fondi(o, fetta(Point(up, zp).buffer(8, 24).union(box(u0 + 0.5, zp - 11, u0 + 2, zp + 11)).convex_hull, -a - 5, -a, 0.4))
    rp = quote("rinvio_selezione")["diametro_perno"] / 2
    meno(o, [passante(P(u1, -s, z), SU, 4.4, -12, 12) for z, s in VITI_STAFFA] + [cil(P(0, -sc, zc), SU, 80, 125, quote(ID)["diametro_centraggio"] / 2, 48, 0.1), cil(P(up, -sc, zp), DX, -40, 40, rp + 0.05, 32, 0.1)])
    return pezzo(ID, [(o, "zinco", ZINCO)])


if __name__ == "__main__":
    genera(ID, crea)
