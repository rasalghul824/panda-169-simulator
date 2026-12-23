"""Due fasce di tenuta e raschiaolio, aperture sfalsate di 120 gradi. Origine al centro dello spinotto."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import GOLE, Matrix, SU, giro, pezzo, piano, sottrai  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "fasce_pistone"


def crea(variante="nuove"):
    q = quote(ID)
    r, c = q["diametro"] / 2 - 0.04, quote("pistone")["altezza_compressione"]
    vecchie = variante != "nuove"
    luce, voci = q["luce"] * (8 if vecchie else 1), []
    for k, (inizio, h) in enumerate(zip(GOLE, (q["altezza_1"], q["altezza_2"], q["altezza_3"]))):
        alto = c - inizio - 0.02
        interno = r - q["spessore_radiale"]
        p = [(interno, alto - h), (r, alto - h), (r, alto), (interno, alto)]
        if k == 2:
            p = [(interno, alto - h), (r, alto - h), (r, alto - h + 0.7), (r - 0.8, alto - h + 0.9), (r - 0.8, alto - 0.9), (r, alto - 0.7), (r, alto), (interno, alto)]
        o = giro(p, (0, 0, 0), SU, 120)
        a = math.radians(120 * k + 40)
        taglio = piano([(-luce / 2, 25), (luce / 2, 25), (luce / 2, 45), (-luce / 2, 45)], alto - h - 3, alto + 3, 0)
        taglio.data.transform(Matrix.Rotation(a, 4, "X"))
        sottrai(o, taglio)
        voci.append((o, ("fascia_1", "fascia_2", "raschiaolio")[k], ((0.30, 0.30, 0.31), 1.0, 0.35) if not vecchie else ((0.35, 0.27, 0.18), 0.9, 0.6)))
    return pezzo(ID, voci)


if __name__ == "__main__":
    genera(ID, crea)
