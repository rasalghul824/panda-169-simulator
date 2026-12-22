"""Vite del cilindretto, da dietro il piatto. Come gli altri bulloni ha l'origine sotto la testa, col gambo verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from minuteria import bullone, genera, quote  # noqa: E402

ID = "vite_cilindretto_post"
def crea(variante="nuova"):
    return bullone(ID, quote(ID), 2.0)

if __name__ == "__main__":
    genera(ID, crea)
