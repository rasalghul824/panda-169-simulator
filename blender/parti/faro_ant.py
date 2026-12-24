"""Faro anteriore destro: scatola, riflettore, vetro. In sede; il sinistro lo specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import F11, PLASTICA, curva, finito, fondi, genera, giro, presa, quote, sottrai, trasparente  # noqa: E402

ID = "faro_ant"


def crea(variante="nuovo"):
    q, t = quote(ID), F11                 # u = verso il centro dell'auto, v = su, w = avanti
    a, k, n = q["larghezza"] / 2, q["altezza"] / 2, q["profondita"]
    sagoma = [(-a, -k * 0.55), (-a * 0.8, -k * 0.9), (-a * 0.2, -k), (a * 0.7, -k * 0.92), (a, -k * 0.6), (a, k * 0.45), (a * 0.75, k * 0.86), (a * 0.1, k), (-a * 0.7, k * 0.8), (-a, k * 0.35)]
    sagoma = curva(sagoma, 4)
    larga, alta = (max(p[i] for p in sagoma) - min(p[i] for p in sagoma) for i in (0, 1))
    sagoma = [(u * 2 * a / larga, v * 2 * k / alta) for u, v in sagoma]
    piccola = [(u * 0.985, v * 0.985) for u, v in sagoma]
    dentro = [(u * 0.93, v * 0.93) for u, v in sagoma]
    fondo_w = n - 150 - 40
    scatola = t.lastra(sagoma, fondo_w, 40, 3)
    parabola = giro([(0, -58), (30, -56), (62, -36), (84, 0), (95, 38), (95, 60), (0, 60)], t.o, t.w, 64)
    sottrai(scatola, t.lastra(dentro, fondo_w + 14, 60, 0.5))
    fondi(scatola, giro([(0, -62), (40, -62), (72, -38), (72, -22), (0, -22)], t.o, t.w, 64))
    sottrai(scatola, t.cil((0, 0, -58.1), (0, 0, 20), 28, 48, 0))
    sottrai(scatola, t.cil((0, 0, -80), (0, 0, 20), 14.2, 48, 0))
    sottrai(scatola, giro([(0, -80), (22, -80), (22, -60), (0, -60)], t.o, t.w, 48))
    sottrai(scatola, giro([(0, -58.15), (30.2, -56.15), (62.3, -36.1), (84.3, -0.1), (95.3, 38), (95.3, 70), (0, 70)], t.o, t.w, 64))
    fondi(scatola, presa("F11 b", 10))
    riflettore = parabola
    sottrai(riflettore, giro([(0, -57.9), (0.0, -54), (29, -53.5), (60, -34), (81.5, 1), (92, 38), (92, 70), (0, 70)], t.o, t.w, 64))
    sottrai(riflettore, t.cil((0, 0, -80), (0, 0, 0), 14.4, 48, 0))
    sottrai(riflettore, t.lastra([(-200, -200), (200, -200), (200, 200), (-200, 200)], 30, 90, 0))
    vetro = t.lastra(piccola, 40.05, 44, 0.8)
    opaco = variante != "nuovo"
    return finito(ID, [(scatola, "scatola", PLASTICA), (riflettore, "riflettore", ((0.86, 0.86, 0.86), 1, 0.12)), (vetro, "vetro", trasparente("vetro", (0.85, 0.88, 0.9), 0.25) if not opaco else trasparente("vetro", (0.6, 0.5, 0.27), 0.8))])


if __name__ == "__main__":
    genera(ID, crea)
