"""Conduttore della quinta, calettato sul primario fuori dalla scatola. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import G, PRIMARIO, TEMPRATO, coppia, fondi, genera, pezzo, scanala  # noqa: E402

ID = "conduttore_quinta"


def crea(variante="nuovo"):
    o, _ = coppia("quinta", True)
    fondi(o, G(PRIMARIO, [(9, 463.1), (18, 463.1), (18, 486.0), (9, 486.0)], 64))
    scanala(o, 24, 12.4, 11.2, PRIMARIO, 460, 489)
    return pezzo(ID, [(o, "acciaio", TEMPRATO)])


if __name__ == "__main__":
    genera(ID, crea)
