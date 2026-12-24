"""Cavo alternatore: dal morsetto B+ al motorino. Percorso da strumenti/percorsi_elettrici.py."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import BRUCIATO, cavo_grosso, finito, genera  # noqa: E402

ID = "cavo_alternatore"


def crea(variante="nuovo"):
    voci = [(o, n, m if n != "occhielli" else ((0.62, 0.62, 0.60), 1.0, 0.35)) for o, n, m in cavo_grosso(ID)]
    if variante != "nuovo":
        voci[-1] = (voci[-1][0], voci[-1][1], BRUCIATO)
    return finito(ID, voci)


if __name__ == "__main__":
    genera(ID, crea)
