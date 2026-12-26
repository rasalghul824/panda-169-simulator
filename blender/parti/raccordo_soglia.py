"""Raccordo della soglia: il fianchetto ai piedi, tra soglia e plancia. In sede, lato destro."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import A, RIVESTIMENTO, SU, asta, finito, fondi, foro, genera, meno, quote, scatola  # noqa: E402
from rivestimenti import RACCORDO_Z, VITI_SOGLIA  # noqa: E402

ID = "raccordo_soglia"


def crea(variante="buono"):
    s = quote(ID)["spessore"]
    z0, z1 = RACCORDO_Z
    p = VITI_SOGLIA["raccordo"]
    y0, y1 = -16.0, 24.0                            # faccia a vista, bordo verso la porta
    o = scatola(31.0, 314.0, y0, y1, z0, z1, 3.0)
    meno(o, [scatola(20.0, 314.0 - s, y0 + s, y1 + 9.0, z0 - 9.0, z1 - s, 1.0)])
    fondi(o, scatola(12.6, 17.55, p.y - 12.0, p.y + 12.0, p.z - 14.0, p.z + 14.0, 0.4))
    fondi(o, scatola(12.6, 60.0, y0 + 0.4, y0 + 4.0, p.z - 14.0, p.z + 14.0, 0.4))
    fondi(o, scatola(12.6, 17.55, y0 + 1.0, p.y, p.z - 14.0, p.z + 14.0, 0.4))
    meno(o, [foro(p, SU, 2.75, 9), scatola(17.7, 45.0, y0 - 9.0, y0 + 9.0, p.z - 8.0, p.z + 8.0, 1.0)])       # finestrella per la chiave
    if variante != "buono":
        meno(o, [scatola(10.0, 90.0, y0 - 5.0, y0 + 6.0, p.z + 9.0, p.z + 11.0, 0)])
    return finito(ID, [(o, "plastica", RIVESTIMENTO)])


if __name__ == "__main__":
    genera(ID, crea)
