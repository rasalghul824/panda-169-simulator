"""Fianco del bagagliaio, in feltro pressato. In sede; il sinistro ha l'apertura della luce G40."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import RIVESTIMENTO, finito, fondi, genera, meno, quote, scatola  # noqa: E402
from interni import FELTRO  # noqa: E402
from rivestimenti import BAGAGLIAIO, box, LUCE_BAGAGLIAIO, P_BAGAGLIAIO, conchiglia  # noqa: E402

ID = "rivestimento_bagagliaio"


def crea(variante="buono", sinistra=False):
    o = conchiglia(BAGAGLIAIO, P_BAGAGLIAIO, quote(ID)["spessore"], box(2250.0, 300.0, 2600.0, 780.0).union(box(2514.0, 700.0, 2600.0, 860.0)), [LUCE_BAGAGLIAIO] if sinistra else [])
    return finito(ID, [(o, "feltro", FELTRO if variante == "buono" else ((0.03, 0.03, 0.035), 0.0, 0.35))], 40)


if __name__ == "__main__":
    genera(ID, crea)
