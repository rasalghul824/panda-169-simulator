"""Cric a pantografo chiuso, nella sua impronta. In sede. Forma semplificata, peso dal libretto."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import scorta as R  # noqa: E402
from porte import A, M, NERO_TELAIO, ZINCATO, asta, finito, fondi, genera, meno, quote, scatola  # noqa: E402
from auto import piastra  # noqa: E402
from superfici import DX, IND, SU  # noqa: E402

ID = "cric"


def crea(variante="buono"):
    q = quote(ID)
    z, y, n = R.ZR, M + 62.0, q["lunghezza"] / 2
    s0 = R.FONDO_CA + R.Q_CA["altezza"] - 60.0
    base = scatola(s0, s0 + 9.4, y - 26.2, y + 26.2, z - 60.0, z + 60.0, 1.0)
    for v in (-1, 1):                               # fianchi della base e della testa
        fondi(base, scatola(s0 + 1.0, s0 + 20.0, *sorted((y + v * 20.5, y + v * 25.0)), z - 42.0, z + 42.0, 0))
        for w in (-1, 1):                           # quattro bracci quasi distesi
            for su, h in ((s0 + 11.0, 1), (s0 + 44.0, -1)):
                a, b = (w * 14.0, su), (w * (n - 15.3), su + h * 8.7)
                p = [(z + a[0], a[1] - 7.0), (z + b[0], b[1] - 7.0), (z + b[0], b[1] + 7.0), (z + a[0], a[1] + 7.0)]
                fondi(base, piastra(p if w > 0 else p[::-1], (0, y + v * 17.7 + 2.35, 0), IND, SU, 4.7, 0))
    testa = scatola(s0 + 48.0, s0 + 56.0, y - 26.2, y + 26.2, z - 36.0, z + 36.0, 1.0)
    for v in (-1, 1):
        fondi(testa, scatola(s0 + 34.2, s0 + 54.7, *sorted((y + v * 20.5, y + v * 25.0)), z - 34.0, z + 34.0, 0))
    fondi(base, testa)
    for w in (-1, 1):                               # snodi, dove passa la vite, e perni di base e testa
        fondi(base, asta(A(s0 + 27.5, y - 22.0, z + w * (n - 14.0)), A(s0 + 27.5, y + 22.0, z + w * (n - 14.0)), 11.0, 32, 0.6))
        for su in (s0 + 11.0, s0 + 44.0):
            fondi(base, asta(A(su, y - 24.5, z + w * 14.0), A(su, y + 24.5, z + w * 14.0), 5.0, 24, 0.4))
    vite = asta(A(s0 + 27.5, y, z - n + 1.0), A(s0 + 27.5, y, z + n - 1.0), 7.2, 32, 0.6)
    meno(base, [asta(A(s0 + 27.5, y, z - n - 9.0), A(s0 + 27.5, y, z + n + 9.0), 7.25, 32, 0)])
    colore = NERO_TELAIO if variante == "buono" else ((0.30, 0.16, 0.09), 0.2, 0.9)
    return finito(ID, [(base, "vernice", colore), (vite, "vite", ZINCATO if variante == "buono" else colore)])


if __name__ == "__main__":
    genera(ID, crea)
