"""Sonda lambda con cavo. z=0 = sotto la testa, punta verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import GOMMA, LAVORATO, fondi, pezzo  # noqa: E402
from comune import tornito  # noqa: E402
from minuteria import FASE, esagono, filetto, genera, quote, tubo3d  # noqa: E402

ID = "sonda_lambda"


def corpo_e_punta(q):
    """Sonda senza cavo, z=0 sotto la testa."""
    r, p = q["diametro_filetto"] / 2, q["passo_filetto"]
    f = filetto(r, p, -12 + FASE - p / 2, -1.0, -q["lunghezza"] + FASE)
    f = [v for v in f if -12 < v[1] < -0.5]
    corpo = tornito("corpo", [(0, -14), (r - 1.4, -14), *f, (r - 0.8, 0.02), (12, 0.02), (12, 2.5), (9, 3), (9, 16), (7.5, 18), (7.5, q["lunghezza"] - 26), (6, q["lunghezza"] - 24), (0, q["lunghezza"] - 24)], 48)
    fondi(corpo, esagono(q["chiave"], 2.2, 12))
    punta = tornito("punta", [(0, -26), (4, -26), (5, -25), (5, -14.02), (0, -14.02)], 32)
    return corpo, punta


def crea(variante="nuova"):
    q = quote(ID)
    corpo, punta = corpo_e_punta(q)
    n = q["lunghezza"] - 24
    cavo = tubo3d("cavo", [(0, 0, n + 0.02), (0, 0, n + 12), (0, 6, n + 24), (0, 20, n + 32), (0, 40, n + 34)], 2.8, 16)
    return pezzo(ID, [(corpo, "acciaio", LAVORATO), (punta, "punta", ((0.30, 0.27, 0.24), 0.6, 0.6) if variante == "nuova" else ((0.75, 0.74, 0.70), 0.0, 0.95)), (cavo, "cavo", GOMMA)])


if __name__ == "__main__":
    genera(ID, crea)
