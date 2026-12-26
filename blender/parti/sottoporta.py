"""Sottoporta: il longherone scatolato tra le due ruote. In sede, lato destro. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scocca import RUGGINE  # noqa: E402
from cellula import SOTTOPORTA, VERNICE, finito, foro, A, DX, GIU, genera, meno, quote, scatola  # noqa: E402

ID = "sottoporta"


def crea(variante="sano"):
    s = quote(ID)["spessore"]
    z0, z1, y0, y1 = SOTTOPORTA
    o = scatola(-45.0, 12.0, y0, y1, z0, z1, 1.5)
    meno(o, [scatola(-45.0 + s, 12.0 - s, y0 + s, y1 - s, z0 + s, z1 - s, 0.5)])
    meno(o, [foro(A(-45.0, 0.0, z), GIU, 6.0, 5) for z in (520.0, 900.0, 1400.0, 1820.0)])          # scolo dell'acqua
    from rivestimenti import STRETTO_SOGLIA, VITI_SOGLIA
    from scocca import SU, dado_saldato, filettato, fondi
    for p in VITI_SOGLIA.values():                  # soglia e suo raccordo
        fondi(o, dado_saldato(p, SU, "vite_rivestimento", STRETTO_SOGLIA))
    meno(o, [filettato(p, SU, "vite_rivestimento") for p in VITI_SOGLIA.values()])
    if variante != "sano":
        meno(o, [foro(A(-45.0, 14.0 - 7 * (k % 2), 1700.0 + 15.3 * k), GIU, 12.0 - 1.5 * abs(k - 2), 6 + k) for k in range(5)])
    return finito(ID, [(o, "vernice_scocca", VERNICE if variante == "sano" else RUGGINE)])


if __name__ == "__main__":
    genera(ID, crea)
