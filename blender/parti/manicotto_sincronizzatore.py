"""Manicotto scorrevole di 3-4 e della quinta. Centrato nell'origine, asse lungo Y."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import TEMPRATO, genera, manicotto, pezzo, quote  # noqa: E402

ID = "manicotto_sincronizzatore"


def crea(variante="nuovo"):
    q = quote(ID)
    o = manicotto((0.0, 0.0), -q["larghezza"] / 2, q["larghezza"] / 2, q["diametro"] / 2, 0.0)
    return pezzo(ID, [(o, "acciaio", TEMPRATO)])


if __name__ == "__main__":
    genera(ID, crea)
