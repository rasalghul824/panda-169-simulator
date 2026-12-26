"""Cursore di prima e seconda: blocchetto che scorre nel mozzo, con la pallina. Origine sull'asse dell'albero, +Y verso il manicotto, lungo Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import FONDO_TASCA, R_PRESSORE, TEMPRATO, TEMPRATO_VECCHIO, Vector, cil, genera, giro, math, pezzo, quote, sottrai  # noqa: E402
from auto import piastra  # noqa: E402

ID = "cursore_sincronizzatore"


def crea(variante="nuovo"):
    q = quote(ID)
    w, n, r = q["larghezza"] / 2, q["lunghezza"] / 2, q["diametro_sfera"] / 2
    o = piastra([(-w, 20.6), (w, 20.6), (w, 25.9), (-w, 25.9)], (0, 0, -n), (1, 0, 0), (0, 1, 0), 2 * n, 0.4)
    sottrai(o, cil((0, 0, 0), Vector((0, 1, 0)), 21.3, 30.0, r + 0.08, 40, 0))
    giu = 0.0 if variante == "nuovo" else 0.5
    c = R_PRESSORE - giu
    palla = giro([(0, c - r), *[(r * math.sin(t), c - r * math.cos(t)) for t in (math.pi * k / 24 for k in range(1, 24))], (0, c + r)], (0, 0, 0), Vector((0, 1, 0)), 40)
    return pezzo(ID, [(o, "corpo", TEMPRATO if variante == "nuovo" else TEMPRATO_VECCHIO), (palla, "sfera", TEMPRATO)])


if __name__ == "__main__":
    genera(ID, crea)
