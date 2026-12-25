"""Mobiletto centrale: torretta della leva del cambio e vaschetta portaoggetti. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import M, RIVESTIMENTO, finito, fondi, genera, meno, quote, scatola  # noqa: E402
from elettrico import P50  # noqa: E402
from mobiletto_comune import CIMA, DIETRO_TORRE, LATI, VASCHETTA_SU, VASCHETTA_Y, VASCHETTA_Z  # noqa: E402

ID = "mobiletto"


def crea(variante="buono"):
    s = quote(ID)["spessore"]
    c, z1, (y0, y1) = CIMA, DIETRO_TORRE, LATI
    o = scatola(115.0, c, y0, y1, 580.0, z1, 4)
    meno(o, [scatola(60.0, c - s, y0 + s, y1 - s, 500.0, z1 - s, 1)])
    # Dietro: vaschetta bassa con due portabicchieri.
    y0, y1 = VASCHETTA_Y                            # piu' stretta: di fianco scorrono i sedili
    v = scatola(*VASCHETTA_SU, y0, y1, z1 - 3.0, VASCHETTA_Z, 4)
    meno(v, [scatola(118.0, 200.0, y0 + s, y1 - s, z1 + s, VASCHETTA_Z - s, 2)])
    fondi(o, v)
    meno(o, [scatola(300.0, 400.0, -766.0, -634.0, 598.0, 716.0, 2)])        # varco della leva, coperto dalla cuffia
    p = P50.o                                       # passaggio del filo della presa, sotto la mostrina
    meno(o, [scatola(VASCHETTA_SU[0] + 6.0, VASCHETTA_SU[0] + 24.0, p.y - 11.0, p.y + 11.0, z1 - 12.0, z1 + 5.0, 0)])
    if variante != "buono":
        meno(o, [scatola(100.0, 170.0, y0 - 9, y0 + 9, 790.0, 797.0, 0)])
    return finito(ID, [(o, "plastica", RIVESTIMENTO)])


if __name__ == "__main__":
    genera(ID, crea)
