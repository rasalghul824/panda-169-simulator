"""Vite di spurgo di plastica, a farfalla. z=0 = sotto la testa, gambo verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from minuteria import chiudi, estruso, fondi, gambo, genera, materiale, quote, rifinisci, tornito, vesti  # noqa: E402

ID = "vite_spurgo_riscaldamento"


def crea(variante="nuova"):
    q = quote(ID)
    r, n = q["diametro_filetto"] / 2, q["lunghezza_filetto"]
    corpo = tornito("vite", [(0, -n), *gambo(r, q["passo_filetto"], n), (7.0, 0.05), (7.0, 3.0), (4.0, 4.0), (0, 4.0)], 48)
    if variante == "nuova":
        fondi(corpo, estruso("ala", [(-8, -1.5), (8, -1.5), (8, 1.5), (-8, 1.5)], 3.0, 13.0, 0.6))
    else:
        fondi(corpo, estruso("ala", [(-8, -1.5), (-1, -1.5), (-2, 1.5), (-8, 1.5)], 3.0, 9.0, 0.3))
    vesti(corpo, materiale("plastica", (0.55, 0.05, 0.04), 0.0, 0.5))
    chiudi(corpo)
    rifinisci(corpo, 35)
    return corpo


if __name__ == "__main__":
    genera(ID, crea)
