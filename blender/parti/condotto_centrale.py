"""Camera dietro le bocchette centrali, coi due innesti per i rami laterali. Passa sotto la radio. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from plancia import A, AVANTI_LARGO, CONDOTTO, GOLA, LARGO, M, R_FORO, RAMO, T, asta, bocca, finito, fondi, genera, meno, scatola  # noqa: E402

ID = "condotto_centrale"


def crea(variante="buono"):
    k = T + 0.4
    ramo = (RAMO[0] + k, RAMO[1] - k, LARGO[2] - 12.0, LARGO[3] + 12.0, RAMO[2] + k, RAMO[3] - k)
    dentro = lambda c: (c[0] + T, c[1] - T, c[2] + T, c[3] - T, c[4] + T, c[5] - T)  # noqa: E731
    o = scatola(*LARGO, 2.0)
    for a in AVANTI_LARGO:
        fondi(o, scatola(*a, 2.0))
    fondi(o, scatola(*GOLA, 0.5))
    fondi(o, scatola(*ramo, 0.3))
    g = dentro(GOLA)
    vuoti = [scatola(*dentro(LARGO), 1.0), *(scatola(*dentro(a)[:4], LARGO[5] - 20, a[5] - T, 1.0) for a in AVANTI_LARGO), scatola(*g[:4], GOLA[4] - 5, 610.0, 0), scatola(ramo[0] + T, ramo[1] - T, ramo[2] - 5, ramo[3] + 5, ramo[4] + T, ramo[5] - T, 0)]
    vuoti += [asta(A(h, y, f - 25), A(h, y, f + 15), R_FORO, 72, 0.1) for h, y, f in map(bocca, ("centro sinistra", "centro destra"))]
    return finito(ID, [(meno(o, vuoti), "plastica", CONDOTTO)])


if __name__ == "__main__":
    genera(ID, crea)
