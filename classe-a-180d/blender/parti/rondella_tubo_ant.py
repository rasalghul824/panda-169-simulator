"""Rondella di rame della vite forata. z=0 = faccia sotto, spessore verso +Z."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import chiudi, materiale, rifinisci, tornito, vesti  # noqa: E402

ID = "rondella_tubo_ant"


def crea(variante="nuova"):
    q = M.quote(ID)
    a, b, s = q["diametro_interno"] / 2, q["diametro_esterno"] / 2, q["spessore"]
    if variante == "nuova":
        p = [(a, 0.1), (a + 0.1, 0), (b - 0.1, 0), (b, 0.1), (b, s - 0.1), (b - 0.1, s), (a + 0.1, s), (a, s - 0.1)]
    else:  # l'impronta dell'occhiello sulle due facce
        m = b - 0.9
        p = [(a, 0.18), (m, 0.18), (m + 0.15, 0), (b, 0.05), (b, s - 0.05), (m + 0.15, s), (m, s - 0.18), (a, s - 0.18)]
    o = tornito(ID, p, 64)
    vesti(o, materiale("rame", (0.80, 0.42, 0.26) if variante == "nuova" else (0.42, 0.24, 0.17), 1.0, 0.35))
    chiudi(o)
    rifinisci(o, 35)
    return o


if __name__ == "__main__":
    M.genera(ID, crea)
