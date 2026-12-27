"""Soffietto del perno di guida. z=0 = faccia del supporto, va verso -Z. Nel gioco si allunga scalando il pezzo."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import chiudi, estruso, materiale, rifinisci, sottrai, tornito, vesti  # noqa: E402

ID = "cuffia_perno_ant"


def crea(variante="nuova"):
    q = M.quote(ID)
    re, ri, n = q["diametro_esterno"] / 2, q["diametro_interno"] / 2, q["lunghezza"] - 0.1
    fuori, dentro, pieghe = [(re, 0), (re, 2.5)], [], 4
    passo = (n - 4.5) / pieghe
    for i in range(pieghe):
        z = 2.5 + i * passo
        fuori += [(re - 2.6, z + passo * 0.5), (re - 0.6 if i < pieghe - 1 else re - 2.0, z + passo)]
        dentro += [(ri + 1.3, z + passo * 0.4), (ri + 2.0, z + passo * 0.95)]
    p = [(ri, 0), *fuori, (re - 2.0, n), (ri, n), (ri, n - 1.6), *reversed(dentro), (ri + 0.4, 1.6)]
    ogg = tornito(ID, [(r, -z) for r, z in p], 48)
    if variante == "rotta":  # strappo tra due pieghe
        for x0, y0, x1, y1, za, zb in ((4.0, -1.3, 14.0, 1.9, -8.37, -4.13), (3.1, 4.2, 9.7, 5.9, -6.61, -3.93)):
            sottrai(ogg, estruso("strappo", [(x0, y0), (x1, y0 - 0.7), (x1, y1 + 0.4), (x0, y1)], za, zb))
    vesti(ogg, materiale("gomma", (0.018, 0.018, 0.018), 0.0, 0.6))
    chiudi(ogg)
    rifinisci(ogg, 50)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
