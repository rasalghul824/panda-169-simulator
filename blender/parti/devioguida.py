"""Devioguida (H5): due leve e il contatto a spirale dell'airbag. In sede sul piantone."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import GRIGIO, H5, NERO, PLASTICA, finito, fondi, genera, giro, presa, quote, sottrai, tondo, unisci  # noqa: E402

ID = "devioguida"


def crea(variante="nuovo"):
    q, t = quote(ID), H5                  # u = destra, w = verso il volante
    r, n = q["diametro_foro"] / 2, q["lunghezza_leva"]
    corpo = t.lastra(tondo(48, 30, 8), -20, 8, 1.0)
    sottrai(corpo, t.cil((0, 0, -40), (0, 0, 40), r, 64, 0.2))
    spirale = giro([(r, 8.05), (43, 8.05), (43, 24), (41, 26), (r + 2, 26), (r, 24)], t.o, t.w, 64)
    prese = unisci([presa(p, 8.1) for p in ("H5", "D110")], "prese")
    leve = []
    for d in (-1, 1):
        rotta = variante != "nuovo" and d < 0
        lunga = n * (0.35 if rotta else 1.0)
        leva = t.cil((d * 48.8, 0, -6), (d * (48 + lunga), 6, -2), 6.5, 24, 1.5)
        if not rotta:
            fondi(leva, t.cil((d * (48 + n * 0.62), 3.6, -3.6), (d * (48 + n), 6, -2), 9.5, 32, 2))
        leve.append(leva)
    return finito(ID, [(corpo, "corpo", PLASTICA), (spirale, "spirale", GRIGIO), (prese, "prese", GRIGIO), (unisci(leve, "leve"), "leve", NERO)])


if __name__ == "__main__":
    genera(ID, crea)
