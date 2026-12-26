"""Ruotino di scorta 135/80 R13 su cerchio 4,50B x 13, sdraiato nel bagagliaio. In sede. La sezione della gomma e il disco sono semplificati."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import math  # noqa: E402

import scorta as R  # noqa: E402
from auto import giro  # noqa: E402
from porte import A, M, NERO_TELAIO, SU, asta, finito, fondi, genera, meno, quote  # noqa: E402

ID = "ruota_scorta"


def crea(variante="buona"):
    q = quote(ID)
    rc, re, m, c = q["diametro_calettamento"] / 2, q["diametro_esterno"] / 2, q["larghezza_canale"] / 2, q["larghezza"] / 2
    p = R.centro(R.MEZZO)
    # Gomma: z positivo = in su, cioe' la faccia interna della ruota.
    mezza = [(rc + 0.4, m - 11.0), (rc + 1.6, m - 2.4), (rc + 3.6, m - 1.3), (rc + 12.0, m - 1.0), (rc + 16.0, m - 0.9), (rc + 20.4, m + 0.8), (rc + 23.0, m + 6.0), (rc + 32.0, c - 1.8), (rc + 48.0, c), (rc + 62.0, c - 1.0), (re - 22.0, c - 9.0), (re - 8.0, c - 17.0), (re - 2.5, c - 24.0)]
    pista = [(re, 34.0), (re, 24.5), (re - 5.0, 24.0), (re - 5.0, 19.0), (re, 18.5), (re, 3.0), (re - 5.0, 2.5)]
    dentro = [(rc + 9.0, m - 11.0), (rc + 14.0, m - 6.0), (rc + 34.0, c - 9.0), (rc + 50.0, c - 8.0), (rc + 64.0, c - 9.5), (re - 24.0, c - 19.0), (re - 12.0, c - 30.0), (re - 11.0, 0.0)]
    fuori = mezza + pista
    fuori = fuori + [(r, -z) for r, z in fuori[::-1]]
    interno = dentro[:-1] + [(r, -z) for r, z in dentro[::-1]]
    if variante != "buona":                         # sgonfia: i fianchi cedono e sporgono
        k = lambda r, z, u: (r, z + u * math.copysign(1, z) * 3.0 * math.exp(-((r - rc - 50.0) / 12.0) ** 2))  # noqa: E731
        fuori, interno = [k(r, z, -1) for r, z in fuori], [k(r, z, -1) for r, z in interno]
    gomma = giro(fuori[::-1] + interno, p, SU, 120)
    # Cerchio: canale col pozzo, disco vicino alla faccia esterna (in giu').
    s = 2.4
    sopra = [(rc + 17.0, m + 7.0), (rc + 16.5, m + 0.0), (rc + 1.0, m - 0.8), (rc - 1.0, m - 12.0), (rc - 1.0, 22.0), (rc - 12.0, 12.0), (rc - 12.0, -12.0), (rc - 1.0, -22.0), (rc - 1.0, -m + 12.0), (rc + 1.0, -m + 0.8), (rc + 16.5, -m), (rc + 17.0, -m - 7.0)]
    sotto = [(rc + 19.2, -m - 6.0), (rc + 18.8, -m - 9.0), (rc + 14.0, -m - 8.0), (rc + 13.8, -m - s), (rc - 2.0, -m - s + 0.2), (rc - 1.0 - s, -m + 11.0), (rc - 1.0 - s, -23.0), (rc - 12.0 - s, -13.0), (rc - 12.0 - s, 13.0), (rc - 1.0 - s, 23.0), (rc - 1.0 - s, m - 11.0), (rc - 2.0, m + s - 0.2), (rc + 13.8, m + s), (rc + 14.0, m + 8.0), (rc + 18.8, m + 9.0), (rc + 19.2, m + 6.0)]
    cerchio = giro(sopra + sotto, p, SU, 120)
    h = R.APPOGGIO - R.MEZZO                        # faccia interna del disco
    rb = q["diametro_foro_centrale"] / 2
    rs = rc - 12.0 - s + 0.6
    disco = giro([(rb, h), (62.0, h), (70.0, h - 7.0), (104.0, h - 12.0), (rs - 9.0, h - 2.0), (rs - 3.2, h + 6.0), (rs - 3.0, h + 37.0), (rs, h + 37.0), (rs, h + 5.0), (rs - 7.0, h - 5.0), (104.0, h - 15.2), (68.0, h - 10.0), (60.0, h - 3.2), (rb, h - 3.2)], p, SU, 120)
    fondi(cerchio, disco)
    ip = q["interasse_fori"] / 2
    fori = [asta(A(R.APPOGGIO - 20.0, M + ip * math.sin(math.pi / 2 * i), R.ZR + ip * math.cos(math.pi / 2 * i)), A(R.APPOGGIO + 12.0, M + ip * math.sin(math.pi / 2 * i), R.ZR + ip * math.cos(math.pi / 2 * i)), 6.6, 28, 0) for i in range(4)]
    fori += [asta(A(R.APPOGGIO - 40.0, M + 104.0 * math.sin(a), R.ZR + 104.0 * math.cos(a)), A(R.APPOGGIO + 12.0, M + 104.0 * math.sin(a), R.ZR + 104.0 * math.cos(a)), 11.0, 32, 0) for a in (math.pi / 6 * i for i in range(12))]
    meno(cerchio, fori)
    nero = ((0.035, 0.035, 0.036), 0.0, 0.85)
    return finito(ID, [(gomma, "gomma", nero), (cerchio, "cerchio", NERO_TELAIO)], 35)


if __name__ == "__main__":
    genera(ID, crea)
