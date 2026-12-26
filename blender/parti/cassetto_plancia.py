"""Cassetto davanti al passeggero: vano fisso e sportello con la maniglia. In sede, chiuso. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from plancia import FINESTRA_CASSETTO, GRIGIO_PLANCIA, NERO_PLANCIA, PELLE, S_PL, finito, fondi, genera, lamiera, meno, profilo, quote, scatola  # noqa: E402

ID = "cassetto_plancia"


def crea(variante="buono"):
    q = quote(ID)
    su0, su1, y0, y1 = FINESTRA_CASSETTO
    m, h = (y0 + y1) / 2, q["larghezza"] / 2
    z1 = 660.0
    z0 = z1 - q["profondita"]
    vano = scatola(498.0, 602.0, m - h, m + h, z0, z1, 1.0)
    meno(vano, [scatola(500.5, 599.5, m - h + 2.5, m + h - 2.5, z0 + 2.5, z1 + 20, 0)])
    from elettrico import H75                       # foro dell'interruttore dell'airbag
    meno(vano, [H75.cil((0, 0, -20), (0, 0, 20), 10.9, 40, 0)])
    sportello = profilo(lamiera(PELLE, -S_PL), y0 + 1.5, y1 - 1.5)
    meno(sportello, [scatola(300, su0 + 6.0, -900, 300, 300, 800, 0), scatola(su1 - 1.5, 1000, -900, 300, 300, 800, 0)])
    if variante == "buono":
        fondi(sportello, scatola(584.0, 596.0, m - 45, m + 45, 662.0, 689.0, 2.0))
    return finito(ID, [(vano, "vano", NERO_PLANCIA), (sportello, "sportello", GRIGIO_PLANCIA)])


if __name__ == "__main__":
    genera(ID, crea)
