"""Tubo centrale: flangia, flessibile, tubo con due perni per i gommini, capo allargato. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scarico import APPESI, BASSO, CALZA, CORRE, DIETRO, DX, FINE_FLESSIBILE, FINE_TUBO, FLESSIBILE, LAMIERA, LINEA_DAVANTI, LINEA_DIETRO, MOTORE, QT, VISSUTO, Y, arrugginito, b, blocco, cavo, finito, flangia, fondi, genera, giro, math, meno, perno, piastra, posa, sagoma_flangia, tubo  # noqa: E402

ID = "tubo_scarico_centrale"


def calza():
    """Flessibile: calza a onde fitte tra due manicotti, vuota dentro."""
    r, z0, z1 = QT["diametro_flessibile"] / 2, 0.0, FINE_FLESSIBILE - FLESSIBILE
    rt = QT["diametro_tubo"] / 2
    onde = 14
    fuori = [(rt + 3, z0), (rt + 3, z0 + 18)]
    for k in range(onde * 4 + 1):
        t = k / (onde * 4)
        fuori.append((r - 1.4 + 1.4 * math.sin(t * onde * 2 * math.pi) - 1.6 * (2 * t - 1) ** 6, z0 + 21 + (z1 - z0 - 42) * t))
    fuori += [(rt + 3, z1 - 18), (rt + 3, z1)]
    dentro = [(rt + 0.06, z1), (rt + 0.06, z1 - 16), (r - 6, z1 - 20), (r - 6, z0 + 20), (rt + 0.06, z0 + 16), (rt + 0.06, z0)]
    return giro(fuori + dentro, (BASSO, Y, FLESSIBILE), DIETRO, 40)


def crea(variante="nuovo"):
    r, s = QT["diametro_tubo"] / 2, QT["spessore"]
    davanti, vuoto = cavo(LINEA_DAVANTI, r, s)
    piatto = flangia(sagoma_flangia(12), 1.6, 1.6 + QT["spessore_flangia"])
    posa(piatto, b(MOTORE))
    fondi(davanti, piatto)
    meno(davanti, [vuoto])

    dietro, vuoto = cavo(LINEA_DIETRO, r, s)
    rc, n = QT["diametro_capo"] / 2, QT["lunghezza_capo"]
    capo = lambda d, e: giro([(0, -n - 14 - d), (r - d, -n - 14 - d), (r - d, -n - 8), (rc - d, -n + 2), (rc - d, e), (0, e)], (CORRE, Y, FINE_TUBO), DIETRO, 48)  # noqa: E731
    fondi(dietro, capo(0, 0))
    for nome, f, v in APPESI:
        if nome.startswith("tubo"):
            fondi(dietro, perno(f, v, 0.9))
    meno(dietro, [vuoto, capo(s, 5), blocco((CORRE, Y, FINE_TUBO - 16), (40, 1.5, 20), 0.2)])   # i tagli lasciano stringere il capo
    fascia = calza()
    if variante != "nuovo":   # calza aperta in basso
        meno(fascia, [piastra([(-19, -7.3), (-6, -3.1), (5, -8.7), (20, -1.9), (8, 5.2), (-4, 9.6), (-17, 2.3)], (BASSO + 12, Y, FLESSIBILE + 66), DX, DIETRO, 30, 0)])
    if variante == "nuovo":
        return finito(ID, [(davanti, "davanti", LAMIERA), (fascia, "flessibile", CALZA), (dietro, "tubo", LAMIERA)])
    return finito(ID, [arrugginito(davanti, "davanti"), (fascia, "flessibile", VISSUTO), arrugginito(dietro, "tubo")])


if __name__ == "__main__":
    genera(ID, crea)
