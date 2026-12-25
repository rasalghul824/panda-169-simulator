"""Mobiletto centrale: torretta della leva del cambio e vaschetta portaoggetti. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import M, RIVESTIMENTO, finito, fondi, genera, meno, quote, scatola  # noqa: E402

ID = "mobiletto"
CIMA, DIETRO_TORRE, LATI = 357.2, 921.0, (-761.0, -612.0)           # altezza e fine della torretta, i suoi due fianchi


def crea(variante="buono"):
    s = quote(ID)["spessore"]
    c, z1, (y0, y1) = CIMA, DIETRO_TORRE, LATI
    o = scatola(115.0, c, y0, y1, 760.0, z1, 4)
    meno(o, [scatola(60.0, c - s, y0 + s, y1 - s, 700.0, z1 - s, 1)])
    # Davanti, sotto la consolle: vaschetta bassa. Dietro arriva la leva del freno a mano.
    y0, y1 = -759.5, -613.5
    v = scatola(116.0, 176.0, y0, y1, 590.0, 775.0, 4)
    meno(v, [scatola(119.0, 200.0, y0 + s, y1 - s, 590.0 + s, 760.0 - s, 2)])
    fondi(o, v)
    meno(o, [scatola(300.0, 400.0, -754.0, -634.0, 790.0, 908.0, 2)])        # varco della leva, coperto dalla cuffia
    if variante != "buono":
        meno(o, [scatola(100.0, 170.0, y0 - 9, y0 + 9, 680.0, 687.0, 0)])
    return finito(ID, [(o, "plastica", RIVESTIMENTO)])


if __name__ == "__main__":
    genera(ID, crea)
