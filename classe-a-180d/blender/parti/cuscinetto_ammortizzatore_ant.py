"""Cuscinetto del supporto: due anelli di plastica che strisciano. Lascia girare molla e stelo quando si sterza. z=0 = spallamento dello stelo."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import minuteria as M  # noqa: E402
import supporto_ammortizzatore_ant as SU  # noqa: E402
from comune import chiudi, materiale, rifinisci, tornito, unisci, vesti  # noqa: E402

ID = "cuscinetto_ammortizzatore_ant"
CIMA = SU.SOTTO - 0.05


def crea(variante="nuovo"):
    q = M.quote(ID)
    ri, re, rc = q["diametro_interno"] / 2, q["diametro_esterno"] / 2, q["diametro_centraggio"] / 2
    fondo = CIMA - q["altezza"]
    piano = fondo + q["altezza_centraggio"]  # qui spinge la molla
    sopra = tornito("sopra", [(ri, CIMA - 0.6), (ri + 0.6, CIMA), (re - 1, CIMA), (re, CIMA - 1), (re, CIMA - 9.5), (re - 1.9, CIMA - 9.5), (re - 1.9, CIMA - 3.4), (52, CIMA - 3.4), (52, CIMA - 5), (48, CIMA - 5), (48, CIMA - 3.4), (ri, CIMA - 3.4)], 128)
    sotto = tornito("sotto", [(ri + 0.2, CIMA - 3.5), (47.9, CIMA - 3.5), (47.9, CIMA - 5.1), (52.1, CIMA - 5.1), (52.1, CIMA - 3.5), (re - 2.1, CIMA - 3.5), (re - 2.1, CIMA - 9.6), (re, CIMA - 9.6), (re, piano + 0.6), (re - 0.6, piano), (rc + 0.8, piano), (rc, piano - 0.8), (rc - 1.4, fondo), (rc - 3.6, fondo), (rc - 3.6, piano + 0.8), (ri + 2.2, piano + 0.8), (ri + 2.2, fondo + 6), (ri + 0.2, fondo + 6)], 128)
    vecchio = variante != "nuovo"
    vesti(sopra, materiale("plastica", (0.03, 0.03, 0.032) if not vecchio else (0.12, 0.11, 0.10), 0, 0.5))
    vesti(sotto, materiale("plastica_chiara", (0.35, 0.35, 0.36) if not vecchio else (0.30, 0.27, 0.23), 0, 0.5))
    for o in (sopra, sotto):
        chiudi(o)
    ogg = unisci([sopra, sotto], ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
