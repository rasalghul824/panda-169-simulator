"""Airbag di chi guida: scatola, generatore, cuscino ripiegato. In sede, dentro il coperchio del volante."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import asta, finito, giro, meno  # noqa: E402
from minuteria import genera, quote  # noqa: E402
from sterzo import PIANTONE, VOLANTE  # noqa: E402
from piantone_sterzo import LATO, SOPRA  # noqa: E402

ID = "airbag_guida"


def crea(variante="buono"):
    r = quote(ID)["diametro"] / 2
    scatola = giro([(17.0, -20.5), (r, -20.5), (r, -9.0), (r - 1.5, -9.0), (r - 1.5, -19.0), (17.0, -19.0)], VOLANTE, PIANTONE, 72)
    generatore = giro([(17.2, -18.9), (36.0, -18.9), (36.0, -11.6), (0, -11.6), (0, -13.4), (17.2, -13.4)], VOLANTE, PIANTONE, 56)
    # Cuscino: pieghe concentriche.
    sopra = [(k, -5.2 + (1.1 if i % 2 else 0.0) - 5.0 * (k / 60.0) ** 3) for i, k in enumerate(range(0, 58, 4))]
    cuscino = giro([(0, -11.4), (36.2, -11.4), (36.2, -18.8), (r - 1.7, -18.8), (r - 1.7, -9.4)] + sopra[::-1], VOLANTE, PIANTONE, 72)
    grigio = ((0.55, 0.55, 0.56), 0.9, 0.45) if variante == "buono" else ((0.40, 0.34, 0.27), 0.7, 0.7)
    return finito(ID, [(scatola, "scatola", grigio), (generatore, "generatore", ((0.70, 0.70, 0.70), 1.0, 0.35)), (cuscino, "cuscino", ((0.80, 0.79, 0.74), 0.0, 0.9))])


if __name__ == "__main__":
    genera(ID, crea)
