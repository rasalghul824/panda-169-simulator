"""Mobiletto centrale: torretta della leva del cambio e vaschetta portaoggetti. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import M, RIVESTIMENTO, finito, fondi, genera, meno, quote, scatola  # noqa: E402
from elettrico import P50  # noqa: E402
from mobiletto_comune import CIMA, DAVANTI_TORRE, DIETRO_TORRE, LATI, VASCHETTA_SU, VASCHETTA_Y, VASCHETTA_Z  # noqa: E402

ID = "mobiletto"


def crea(variante="buono"):
    s = quote(ID)["spessore"]
    c, z0, z1, (y0, y1) = CIMA, DAVANTI_TORRE, DIETRO_TORRE, LATI
    o = scatola(115.0, c, y0, y1, z0, z1, 4)
    meno(o, [scatola(60.0, c - s, y0 + s, y1 - s, z0 - 60.0, z1 - s, 1)])
    # Davanti, sotto la consolle: vaschetta bassa. Dietro arriva la leva del freno a mano.
    y0, y1 = VASCHETTA_Y
    f, d = VASCHETTA_Z
    v = scatola(*VASCHETTA_SU, y0, y1, f, d, 4)
    meno(v, [scatola(VASCHETTA_SU[0] + 3.0, 200.0, y0 + s, y1 - s, f + s, z0 - s, 2)])
    fondi(o, v)
    meno(o, [scatola(300.0, 400.0, -754.0, -634.0, z0 + 30.0, z1 - 13.0, 2)])        # varco della leva, coperto dalla cuffia
    p = P50.o                                       # passaggio del filo della presa, sotto la mostrina
    meno(o, [scatola(VASCHETTA_SU[0] + 6.0, VASCHETTA_SU[0] + 24.0, p.y - 11.0, p.y + 11.0, f - 5.0, f + 12.0, 0)])
    if variante != "buono":
        meno(o, [scatola(100.0, 170.0, y0 - 9, y0 + 9, 690.0, 697.0, 0)])
    return finito(ID, [(o, "plastica", RIVESTIMENTO)])


if __name__ == "__main__":
    genera(ID, crea)
