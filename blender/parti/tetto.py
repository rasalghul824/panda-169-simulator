"""Tetto con tre centine. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cellula import A, M, MEZZO_TETTO, SU, TINTA, davanti_tetto, dietro_tetto, finito, fondi, genera, lin, meno, quote, tetto, tra  # noqa: E402

ID = "tetto"


def crea(variante="nuovo"):
    s = quote(ID)["spessore"]
    dd = lin(-MEZZO_TETTO, MEZZO_TETTO, 41)

    def colpo(z, d):
        return 0.0 if variante == "nuovo" else 9.0 * 2.718 ** (-((z - 1620.0) ** 2 + (d - 180.0) ** 2) / 5000.0)

    def foglio(z0, z1, n, giu):
        return [[A(tetto(z, d) - giu - (colpo(z, d) if giu < 2 else 0), M + d, z) for z in [z0(d) + (z1(d) - z0(d)) * k / (n - 1) for k in range(n)]] for d in dd]

    o = tra(foglio(davanti_tetto, dietro_tetto, 48, 0.0), foglio(davanti_tetto, dietro_tetto, 48, s))
    for z in (960.0, 1420.0, 2560.0):
        a, c = (lambda d, z=z: z - 24.0), (lambda d, z=z: z + 24.0)
        centina = tra(foglio(a, c, 4, s - 0.3), foglio(a, c, 4, s + 16.0))
        dd = lin(-MEZZO_TETTO + 1.2, MEZZO_TETTO - 1.2, 41)          # scatolata, di lamiera
        a, c = (lambda d, z=z: z - 22.8), (lambda d, z=z: z + 22.8)
        meno(centina, [tra(foglio(a, c, 4, s + 0.9), foglio(a, c, 4, s + 14.8))])
        dd = lin(-MEZZO_TETTO, MEZZO_TETTO, 41)
        fondi(o, centina)
    return finito(ID, [(o, "carrozzeria", TINTA)], 40)


if __name__ == "__main__":
    genera(ID, crea)
