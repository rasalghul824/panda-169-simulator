"""Sensore di giri davanti alla ruota fonica, con la sua staffa sulla pompa olio. Punta verso -Y di Godot."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, PLASTICA, blocco, fondi, giro, pezzo, somma, sottrai  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "sensore_giri"


def crea(variante="nuovo"):
    q = quote(ID)
    r, n = q["diametro"] / 2, q["lunghezza"]
    # Nel suo sistema: x = distribuzione, y = indietro (testa), z = basso.
    corpo = giro([(0, -n), (r - 0.5, -n), (r, -n + 0.5), (r, -1), (r + 3, -1), (r + 3, 3), (r - 1, 4), (r - 1, 14), (0, 14)], (0, 0, 0), (0, 1, 0), 40)
    fondi(corpo, blocco((0, 14, 6), (7, 6, 14), 1.5))
    staffa = somma([blocco((-22, -5.5, 0), (22, 1.5, 11), 0.3), blocco((-44, -5.5, 21), (5.8, 1.35, 28), 0.3), blocco((-44, -8.4, 43), (5.5, 1.55, 5.7), 0.2)])
    sottrai(staffa, giro([(0, -20), (r + 0.05, -20), (r + 0.05, 20), (0, 20)], (0, 0, 0), (0, 1, 0), 40))
    return pezzo(ID, [(corpo, "plastica", PLASTICA if variante == "nuovo" else ((0.12, 0.08, 0.05), 0.0, 0.95)), (staffa, "staffa", ACCIAIO_SCURO)])


if __name__ == "__main__":
    genera(ID, crea)
