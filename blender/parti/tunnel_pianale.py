"""Dorso al centro del pianale, sotto la leva del cambio: irrigidisce il piano e porta la leva. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cellula import DX, IND, SU, TUNNEL, VERNICE, finito, fondi, genera, piastra, quote, scatola  # noqa: E402
from scocca import SU_DAVANTI, lamiera  # noqa: E402

ID = "tunnel_pianale"


def crea(variante="unica"):
    s = quote(ID)["spessore"]
    z0, z1, y0, y1, h = TUNNEL
    b0 = SU_DAVANTI + quote("pianale")["spessore"] + 0.05
    linea = [(y0 - 22, b0), (y0, b0), (y0 + 16, b0 + h), (y1 - 16, b0 + h), (y1, b0), (y1 + 22, b0)]
    o = piastra(lamiera(linea, s)[::-1], (0, 0, z0), DX, SU, z1 - z0, 0)
    return finito(ID, [(o, "vernice_scocca", VERNICE)])


if __name__ == "__main__":
    genera(ID, crea)
