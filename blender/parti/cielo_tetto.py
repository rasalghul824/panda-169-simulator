"""Cielo: il pannello sotto il tetto. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import G10, A, CHIARO, M, davanti_tetto, dietro_tetto, finito, genera, lin, meno, quote, tetto, tra  # noqa: E402

ID = "cielo_tetto"


def crea(variante="buono"):
    s = quote(ID)["spessore"]
    dd = lin(-540.0, 540.0, 31)
    molle = 0.0 if variante == "buono" else 26.0

    def f(g):
        righe = []
        for d in dd:
            zz = [davanti_tetto(d) + 34 + (dietro_tetto(d) - 70 - davanti_tetto(d) - 34) * k / 40 for k in range(41)]
            righe.append([A(tetto(z, d) - 21.0 - g - 10.0 * (d / 540.0) ** 4 - molle * 2.718 ** (-((z - 1700.0) ** 2 + d * d) / 60000.0), M + d, z) for z in zz])
        return righe

    o = tra(f(0.0), f(s))
    meno(o, [G10.box(-44.5, 44.5, -28.5, 28.5, -30.0, 60.0, 0)])      # apertura della plafoniera
    import rivestimenti as R                        # fori delle viti delle alette
    from interni import SU, foro
    for p in R.VITI_ALETTA:
        meno(o, [foro(A(-p.x, y, p.z), SU, 4.17, 40) for y in (p.y, 2 * M - p.y)])
    return finito(ID, [(o, "tessuto", CHIARO)], 40)


if __name__ == "__main__":
    genera(ID, crea)
