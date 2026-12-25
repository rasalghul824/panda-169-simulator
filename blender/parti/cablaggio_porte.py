"""Cablaggio delle porte, dal body computer agli innesti dei montanti: un solido per tratto, spine e occhielli di massa. Percorso da strumenti/percorsi_elettrici.py."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import RAME, fascio, finito, genera  # noqa: E402

ID = "cablaggio_porte"


def crea(variante="nuovo"):
    voci = fascio(ID)
    if variante != "nuovo":           # un tratto mostra il rame: guaina consumata
        n = max(range(len(voci) - 1), key=lambda i: len(voci[i][0].data.vertices) if voci[i][1] != "spine" else 0)
        voci[n] = (voci[n][0], voci[n][1], RAME)
    return finito(ID, voci)


if __name__ == "__main__":
    genera(ID, crea)
