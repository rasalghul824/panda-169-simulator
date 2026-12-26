"""Fascetta di plastica che tiene i due tubi freno sotto il pianale. Origine: tra i due tubi, a meta' della fascetta. X = basso, Y = verso la ruota destra, Z = indietro."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import asta, finito, fondi, meno, piastra  # noqa: E402
from freni import fascette  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "fascetta_tubi_freno"


def crea(variante="buona"):
    q = quote(ID)
    c, d, pianale = fascette()
    m, s, r = q["larghezza"] / 2, q["spessore"] / 2, q["diametro_tubo"] / 2
    alto = -(pianale + c.x) + 0.3                   # x locale della faccia sotto il pianale
    o = piastra([(alto, -m), (5.2, -m), (5.2, m), (alto, m)], (0, 0, -s), (1, 0, 0), (0, 1, 0), 2 * s, 0.6)
    fondi(o, asta((alto - 6.5, 0, 0), (alto + 1.0, 0, 0), 2.9, 24, 0.4))        # bottone che entra nel pianale
    fondi(o, asta((alto - 6.3, 0, 0), (alto - 3.4, 0, 0), 4.2, 24, 0.9))
    for v in (-1, 1):                               # sedi dei tubi, aperte in basso quanto basta per farli scattare
        meno(o, [asta((0, v * d, -s - 2.0), (0, v * d, s + 2.0), r + 0.06, 40, 0), piastra([(0, v * d - r * 0.72), (9.0, v * d - r * 0.95), (9.0, v * d + r * 0.95), (0, v * d + r * 0.72)], (0, 0, -s - 2.0), (1, 0, 0), (0, 1, 0), 2 * s + 4.0, 0)])
    if variante != "buona":                         # manca il lato di un tubo
        meno(o, [piastra([(-2.0, d - 1.1), (9.0, d - 1.1), (9.0, 40.0), (-2.0, 40.0)], (0, 0, -s - 2.0), (1, 0, 0), (0, 1, 0), 2 * s + 4.0, 0)])
    return finito(ID, [(o, "plastica", ((0.03, 0.03, 0.032), 0.0, 0.6))])


if __name__ == "__main__":
    genera(ID, crea)
