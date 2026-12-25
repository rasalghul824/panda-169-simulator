"""Pannello laterale dietro, di fianco allo schienale. Aperto davanti in basso: a destra ci passa il bocchettone. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import RIVESTIMENTO, finito, fondi, genera, meno, quote, scatola  # noqa: E402
from rivestimenti import P_PANNELLO, PANNELLO, VITI_PANNELLO, box, conchiglia, pozzetto  # noqa: E402

ID = "pannello_laterale_post"


def crea(variante="buono"):
    z0, s0, z1, s1 = PANNELLO.bounds
    o = conchiglia(PANNELLO, P_PANNELLO, quote(ID)["spessore"], box(z0 - 50, s0 - 50, z0 + 76.0, 760.0))
    for z, su in VITI_PANNELLO:
        pozzetto(o, z, su, P_PANNELLO)
    if variante != "buono":
        z, su = VITI_PANNELLO[0]
        meno(o, [scatola(su - 90.0, su - 11.0, -200.0, 200.0, z - 1.0, z + 1.0, 0)])
    return finito(ID, [(o, "plastica", RIVESTIMENTO)], 40)


if __name__ == "__main__":
    genera(ID, crea)
