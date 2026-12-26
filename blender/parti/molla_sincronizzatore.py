"""Molla del sincronizzatore, montata in folle: fondo della tasca in y=0, spire verso +Y."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import ACCIAIO_SCURO, Vector, genera, math, pezzo, quote  # noqa: E402
from auto import tubo  # noqa: E402

ID = "molla_sincronizzatore"


def crea(variante="nuova"):
    q = quote(ID)
    f, n = q["diametro_filo"] / 2, q["spire"]
    r, lunga = q["diametro_esterno"] / 2 - f, q["lunghezza"] - 0.1 - 2 * f
    fine = n if variante == "nuova" else n * 0.55
    punti = [Vector((r * math.cos(2 * math.pi * t), 0.05 + f + lunga * t / n, r * math.sin(2 * math.pi * t))) for t in (fine * k / 90 for k in range(91))]
    return pezzo(ID, [(tubo(punti, f, 8), "acciaio", ACCIAIO_SCURO)])


if __name__ == "__main__":
    genera(ID, crea)
