"""Rullo del sincronizzatore. Centrato nell'origine: +Y verso il manicotto, asse del rullo lungo X."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import TEMPRATO, TEMPRATO_VECCHIO, cil, genera, pezzo, quote, scatola, sottrai  # noqa: E402
from motore import Vector  # noqa: E402

ID = "rullo_sincronizzatore"


def crea(variante="nuovo"):
    q = quote(ID)
    r, n = q["diametro"] / 2, q["lunghezza"] / 2
    o = cil((0, 0, 0), Vector((1, 0, 0)), -n, n, r, 40, 0.3)
    if variante != "nuovo":                         # appiattito dove tocca la tacca
        sottrai(o, cil((0, 0, 0), Vector((0, 1, 0)), r - 0.55, r + 3.0, 9.0, 32, 0))
    return pezzo(ID, [(o, "acciaio", TEMPRATO if variante == "nuovo" else TEMPRATO_VECCHIO)])


if __name__ == "__main__":
    genera(ID, crea)
