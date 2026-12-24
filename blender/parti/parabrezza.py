"""Parabrezza stratificato, incollato. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import A, M, SU, finito, genera, lato_parabrezza, lin, meno, quote, tetto, davanti_tetto, tra, vetro, z_parabrezza  # noqa: E402

ID = "parabrezza"


def crea(variante="buono"):
    s = quote(ID)["spessore"]

    def foglio(giu):
        righe = []
        for t in lin(-1.0, 1.0, 41):
            r = []
            for k in range(26):
                su = 790.0 + (1256.0 - 790.0) * k / 25
                for _ in range(3):                  # in alto segue la curva del tetto
                    d = t * lato_parabrezza(su)
                    cima = tetto(davanti_tetto(d), d) - 4.0
                    su = 790.0 + (cima - 790.0) * k / 25
                r.append(A(su - giu * 0.807, M + d, z_parabrezza(su, d) + giu * 0.59))
            righe.append(r)
        return righe

    o = tra(foglio(0.0), foglio(s))
    if variante != "buono":                         # scheggia davanti a chi guida
        from porte import Vector, asta
        p = A(1010.0, M - 310.0, z_parabrezza(1010.0, 310.0))
        n = Vector((0.807, 0, 0.59))
        meno(o, [asta(p - n * 6, p + n * 1.6, 4.0, 9, 0.1)])
    return finito(ID, [(o, "vetro", vetro())])


if __name__ == "__main__":
    genera(ID, crea)
