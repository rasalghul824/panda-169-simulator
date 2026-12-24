"""Resistenza delle velocita' della ventola: piastrina fuori, spirali nel condotto. In sede."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import A, GIOCO, RESISTENZA, VITI_RESISTENZA, finito, fondi, foro, genera, meno, quote, scatola, tubo  # noqa: E402

ID = "resistenza_ventola"


def crea(variante="nuova"):
    q = quote(ID)
    c, m, h = RESISTENZA, q["lunghezza"] / 2, q["larghezza"] / 2
    su, y = -c.x, c.y + GIOCO
    corpo = scatola(su - m, su + m, y, y + 3.0, c.z - h, c.z + h, 0.5)
    fondi(corpo, scatola(su - 18, su + 18, y + 2, y + 20, c.z - 9, c.z + 9, 1.0))
    fondi(corpo, scatola(su - 20, su + 20, y - 9, y + 1, c.z - 11, c.z + 11, 0.5))
    meno(corpo, [scatola(su - 16, su + 16, y + 9, y + 25, c.z - 7, c.z + 7, 0.3)] + [foro(p, v, quote("vite_riscaldatore")["diametro_filetto"] / 2 + 0.4, 8) for p, v in VITI_RESISTENZA])
    rotta = variante != "nuova"
    spirali = []
    for k, d in enumerate((-11.0, 0.0, 11.0)):
        if rotta and k == 1:
            continue
        n = 72
        punti = [A(su + d, y - 8.5, c.z + 7), A(su + d, y - 13, c.z + 7)] + [A(su + d + 3.4 * math.sin(2 * math.pi * i / 12), y - 16 - 3.4 * math.cos(2 * math.pi * i / 12), c.z + 7 - 14 * i / n) for i in range(n + 1)] + [A(su + d, y - 13, c.z - 7.8), A(su + d, y - 8.5, c.z - 7.8)]
        spirali.append(tubo(punti, 0.55, 8))
    for o in spirali:
        fondi(corpo, o)
    return finito(ID, [(corpo, "plastica", ((0.30, 0.27, 0.20), 0.0, 0.7) if not rotta else ((0.07, 0.05, 0.04), 0.0, 0.95))])


if __name__ == "__main__":
    genera(ID, crea)
