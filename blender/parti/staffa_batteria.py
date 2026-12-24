"""Fascia che ferma la batteria: agganciata dietro sotto il supporto, passa sopra il coperchio e si stringe davanti con una vite. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scocca import BORDO_B, DX, GIOCO, IND, PLASTICA_FASCIA, SU, SU_COPERCHIO, SU_PIANO_B, QSB, VITE_CINGHIA, Y_CINGHIA, Z_DAVANTI, finito, foro, genera, lamiera, meno, piastra, quote  # noqa: E402

ID = "staffa_batteria"


def crea(variante="nuova"):
    q = quote(ID)
    s, h = q["spessore"], q["larghezza"] / 2
    piede, gancio = SU_PIANO_B + GIOCO, SU_PIANO_B - QSB["spessore"] - GIOCO
    # Faccia interna, da dietro in avanti; lo spessore va verso fuori.
    linea = [(gancio, BORDO_B - 16), (gancio, BORDO_B + GIOCO), (SU_COPERCHIO + 0.1, BORDO_B + GIOCO), (SU_COPERCHIO + 0.1, Z_DAVANTI), (piede, Z_DAVANTI), (piede, VITE_CINGHIA.z - 13)]
    o = piastra(lamiera(linea[::-1], s) if _fuori(linea[::-1], s) else lamiera(linea, s), (0, Y_CINGHIA - h, 0), SU, IND, 2 * h, 0.3)
    meno(o, [foro(VITE_CINGHIA, SU, 4.6, 8)])
    if variante != "nuova":                         # strappata a meta' della parte alta
        from scocca import scatola
        meno(o, [scatola(SU_COPERCHIO - 5, SU_COPERCHIO + 10, Y_CINGHIA - h - 1, Y_CINGHIA + h * 0.55, -52, -49.5, 0)])
    return finito(ID, [(o, "fascia", PLASTICA_FASCIA)])


def _fuori(linea, s):
    """Lo spessore deve crescere sopra il coperchio, non dentro la batteria."""
    return max(p[0] for p in lamiera(linea, s)) > max(p[0] for p in linea) + s / 2


if __name__ == "__main__":
    genera(ID, crea)
