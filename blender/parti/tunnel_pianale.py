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
    from elettrico import DADI_M60, M60              # prigionieri della centralina airbag
    from auto import asta, giro
    from minuteria import gambo
    from comune import fondi
    fondi(o, scatola(113.4, M60[0] - 0.15, -795.0, -603.0, 470.4, 566.0, 0))     # staffa saldata: i prigionieri di fianco cadono oltre il piano del dorso
    fondi(o, scatola(113.4, M60[0] + 1.05, -716.0, -692.5, 564.0, 592.4, 0))     # e il suo lembo per la massa C50
    for z, y in DADI_M60:
        fondi(o, giro([*gambo(3.0, 1.0, 9.0), (2.9, 0.4), (4.4, 0.5), (4.4, 3.0), (0, 3.0), (0, -9.0)], (-(M60[0] + 0.2), y, z), (1, 0, 0), 32))
    return finito(ID, [(o, "vernice_scocca", VERNICE)])


if __name__ == "__main__":
    genera(ID, crea)
