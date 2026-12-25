"""Rivestimento basso del montante centrale destro: copre l'arrotolatore. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import RIVESTIMENTO, finito, fondi, genera, meno, quote, scatola  # noqa: E402
from rivestimenti import P_SOTTO, SOTTO_M, VITE_MONTANTE, box, conchiglia, pozzetto  # noqa: E402

ID = "rivestimento_montante_inf"


def crea(variante="buono"):
    z0, s0, z1, s1 = SOTTO_M.bounds
    o = conchiglia(SOTTO_M, P_SOTTO, quote(ID)["spessore"], box(z0 + 5, s1 - 6, z1 - 5, s1 + 50).union(box(z0 - 50, s0 - 50, z1 + 50, s0 + 6)))      # sotto passano i fili della porta dietro
    pozzetto(o, *VITE_MONTANTE, P_SOTTO)
    if variante != "buono":
        meno(o, [scatola(150.0, 152.0, -60.0, 60.0, z0 - 9, z0 + 48.0, 0)])
    return finito(ID, [(o, "plastica", RIVESTIMENTO)], 40)


if __name__ == "__main__":
    genera(ID, crea)
