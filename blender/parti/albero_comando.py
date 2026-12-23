"""Albero di comando: sale e scende per scegliere, gira per innestare. In folle, nel piano di 3a e 4a. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import ACCIAIO_SCURO, ASTE, COMANDO, LAVORATO, P, Point, QC, SU, box, cil, fondi, genera, pezzo, piastra_su, sottrai, unisci  # noqa: E402

ID = "albero_comando"


def crea(variante="nuovo"):
    z, s = COMANDO
    u, rd = ASTE["34"], QC["raggio_dito"]
    o = cil(P(0, -s, z), SU, u - 6, 140, QC["diametro"] / 2, 48, 0.8)
    fondi(o, piastra_su(Point(z, s).buffer(7.6, 24).union(box(z - rd, s - 3, z, s + 3)).union(Point(z - rd, s).buffer(4.9, 24)), u - 5, u + 5))
    leve = cil(P(0, -s, z), SU, 127, 136, 11, 48, 0.6)
    fondi(leve, piastra_su(box(z - 6, s - 45, z + 6, s), 128, 133))
    fondi(leve, piastra_su(box(z - 38, s - 6, z, s + 6), 128, 133))
    sottrai(leve, cil(P(0, -s, z), SU, 110, 150, QC["diametro"] / 2 + 0.02, 48, 0.1))
    perni = [cil(P(0, -s + 39, z), SU, 133.02, 143, 4.5, 24, 1.0), cil(P(0, -s, z - 32), SU, 133.02, 143, 4.5, 24, 1.0)]
    return pezzo(ID, [(o, "acciaio", ACCIAIO_SCURO if variante == "nuovo" else ((0.30, 0.19, 0.12), 0.8, 0.5)), (leve, "leve", ((0.55, 0.52, 0.42), 0.9, 0.4)), (unisci(perni, "p"), "perni", LAVORATO)])


if __name__ == "__main__":
    genera(ID, crea)
