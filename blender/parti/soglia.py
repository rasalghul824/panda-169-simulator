"""Soglia della porta anteriore destra: copre il sottoporta, dal tappeto alla battuta della porta. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import A, DX, IND, RIVESTIMENTO, SU, finito, foro, genera, meno, piastra, quote, scatola  # noqa: E402
from rivestimenti import SOGLIA_Z, VITI_SOGLIA  # noqa: E402
from comune import lamiera  # noqa: E402

ID = "soglia"


def profilo(s):
    """(y, su): dal bordo del tappeto, sopra il sottoporta, su lungo la battuta della porta."""
    return lamiera([(27.0, 56.0), (25.5, 40.0), (17.0, 33.5), (-24.0, 31.0), (-30.0, 30.8)], -s)


def crea(variante="buona"):
    s = quote(ID)["spessore"]
    z0, z1 = SOGLIA_Z
    p = VITI_SOGLIA[ID]
    o = piastra(profilo(s), (0, 0, z0), DX, SU, z1 - z0, 0.2)
    from interni import asta, fondi
    fondi(o, asta(A(12.6, p.y, p.z), A(32.5, p.y, p.z), 9.6, 48, 0.3))
    meno(o, [asta(p - SU * 0.03, p + SU * 60.0, 7.2, 44, 0), foro(p, SU, 2.75, 9)])
    # Due agganci sotto.
    for k, z in enumerate((720.0, 1000.0)):
        if variante == "buona" or k:
            fondi(o, scatola(13.0, 32.0, -20.0, -17.0, z - 15.0, z + 15.0, 0.3))
    if variante != "buona":
        meno(o, [scatola(20.0, 70.0, 5.0, 40.0, 820.0, 822.0, 0)])
    return finito(ID, [(o, "plastica", RIVESTIMENTO)])


if __name__ == "__main__":
    genera(ID, crea)
