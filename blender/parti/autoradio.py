"""Autoradio a un posto (M94) nella sede del vano centrale: cassa, frontalino, tasti e manopola. In sede, senza marchi."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import Z_AUTORADIO, asta, finito, fondi, genera, meno, presa, quote  # noqa: E402
from plancia import A, IND, M, RADIO, scatola  # noqa: E402

ID = "autoradio"


def crea(variante="buona"):
    q = quote(ID)
    m, a, h = (RADIO[0] + RADIO[1]) / 2, q["larghezza"] / 2, q["altezza"] / 2
    fine = Z_AUTORADIO + q["profondita"]
    cassa = scatola(m - h, m + h, M - a, M + a, Z_AUTORADIO, fine, 0.6)
    for p in ("M94", "M94 C"):
        fondi(cassa, presa(p, 8.2))
    s = lambda s0, s1, y0, y1, z0, z1, k=0.4: scatola(m + s0, m + s1, M + y0, M + y1, fine + z0, fine + z1, k)  # noqa: E731
    fronte = s(-29.5, 29.5, -94.5, 94.5, 0.15, 11.0, 2.0)
    meno(fronte, [asta(A(m + v, M + d * 90.0, fine + 3.0), A(m + v, M + d * 90.0, fine + 20.0), 1.5, 16, 0) for v in (-14, 14) for d in (-1, 1)])     # fori delle chiavi a U
    fondi(fronte, s(18.5, 21.0, -40.0, 72.0, 10.5, 11.6, 0.2))          # bordo della fessura del CD
    schermo = s(-6.0, 15.0, -36.0, 62.0, 11.05, 11.7, 0.1)
    tasti = [s(-22.0, -11.0, -36.0 + 17.0 * k, -22.0 + 17.0 * k, 11.05, 13.2, 0.6) for k in range(6)]
    for t in tasti[1:]:
        fondi(tasti[0], t)
    c = A(m + 1.0, M - 64.0, fine)
    manopola = asta(c + IND * 11.05, c + IND * 25.0, 15.0, 48, 1.2)
    meno(manopola, [asta(c + IND * 24.0, c + IND * 30.0, 11.0, 48, 0)])
    acceso = ((0.10, 0.22, 0.30), 0.0, 0.2) if variante == "buona" else ((0.02, 0.02, 0.022), 0.0, 0.2)
    nero = ((0.04, 0.04, 0.042), 0.0, 0.5)
    return finito(ID, [(cassa, "cassa", ((0.62, 0.62, 0.60), 1.0, 0.4)), (fronte, "fronte", nero), (schermo, "schermo", acceso), (tasti[0], "tasti", ((0.09, 0.09, 0.095), 0.0, 0.45)), (manopola, "manopola", nero)])


if __name__ == "__main__":
    genera(ID, crea)
