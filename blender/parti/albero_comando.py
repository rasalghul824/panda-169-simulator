"""Albero di comando: sale e scende per scegliere, gira per innestare. Il collare lo muove il rinvio, la leva con la sfera il cavo d'innesto. In folle, nel piano di 3a e 4a. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import ACCIAIO_SCURO, ASTE, COLLARE, COMANDO, LAVORATO, P, Point, QC, SFERA_INNESTO, SU, box, cil, fondi, genera, giro, pezzo, piastra_su, sottrai  # noqa: E402

from comandi_sfere import sfera_con_gambo  # noqa: E402

ID = "albero_comando"


def crea(variante="nuovo"):
    z, s = COMANDO
    u, rd = ASTE["34"], QC["raggio_dito"]
    r = QC["diametro"] / 2
    o = cil(P(0, -s, z), SU, u - 6, 154, r, 48, 0.8)
    fondi(o, piastra_su(Point(z, s).buffer(7.6, 24).union(box(z - rd, s - 3, z, s + 3)).union(Point(z - rd, s).buffer(4.9, 24)), u - 5, u + 5))
    # Collare con la gola per i pioli del rinvio.
    collare = giro([(r + 0.02, COLLARE - 6), (13, COLLARE - 6), (13, COLLARE - 3), (8.2, COLLARE - 3), (8.2, COLLARE + 3), (13, COLLARE + 3), (13, COLLARE + 6), (r + 0.02, COLLARE + 6)], P(0, -s, z), SU, 64)
    # Leva d'innesto col contrappeso dalla parte davanti: aiuta la marcia a entrare.
    us, ss, zs = SFERA_INNESTO
    leve = cil(P(0, -s, z), SU, 145, 153, 11, 48, 0.6)
    fondi(leve, piastra_su(box(z - 6, ss, z + 6, s).union(Point(z, ss).buffer(7, 24)), 146, 151))
    fondi(leve, piastra_su(box(z - 40, s - 6, z, s + 6), 146, 151))
    fondi(leve, piastra_su(box(z - 48, s - 14, z - 26, s + 14), 143, 154, 1.5))
    sottrai(leve, cil(P(0, -s, z), SU, 130, 170, r + 0.02, 48, 0.1))
    perni = sfera_con_gambo(P(us, -ss, zs), SU, QC["diametro_sfera"] / 2, us - 151.02)
    return pezzo(ID, [(o, "acciaio", ACCIAIO_SCURO if variante == "nuovo" else ((0.30, 0.19, 0.12), 0.8, 0.5)), (leve, "leve", ((0.55, 0.52, 0.42), 0.9, 0.4)), (collare, "collare", LAVORATO), (perni, "perni", LAVORATO)])


if __name__ == "__main__":
    genera(ID, crea)
