"""Pastiglia freno posteriore, uguale dentro e fuori. Origine sull'asse del pistoncino, z=0 = dorso, +Z = verso il disco, +Y = verso il bordo del disco."""
import sys
from pathlib import Path

from shapely import affinity

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import freno_post as R  # noqa: E402
import minuteria as M  # noqa: E402
from comune import carica, chiudi, estruso, grana, materiale, rettangolo, rifinisci, sottrai, unisci, vesti  # noqa: E402
from pastiglia_int_ant import prisma  # noqa: E402

ID = "pastiglia_freno_post"


def crea(variante="nuova"):
    q, spessore = M.quote(ID), carica(ID)["varianti"][variante]["spessore"]
    zl = q["spessore_lamierino"]
    zp = zl + q["spessore_piastra"]

    def lastra(area, z0, z1, smusso):
        area = affinity.translate(area, 0, -q["raggio_montaggio"]).simplify(0.03)
        return estruso("lastra", list(area.exterior.coords)[:-1], z0, z1, smusso)

    piastra, attrito = R.piastra(), R.attrito()
    ferro = lastra(piastra, zl, zp, 0.4)
    freno = lastra(attrito, zp, zp + spessore, 0.0)
    if spessore > 4:
        sottrai(freno, estruso("taglio", rettangolo(-1.3, 1.3, -60, 60), zp + 3.0, zp + 30))
        alto = zp + spessore
        for s in (-1, 1):
            sottrai(freno, prisma([(s * 31, alto + 0.01), (s * 46, alto - 3.8), (s * 46, alto + 5), (s * 31, alto + 5)], -60, 60))
    dietro = lastra(piastra.intersection(attrito.buffer(1.0)).buffer(-2.0), 0, zl, 0.0)
    nuova = variante == "nuova"
    vesti(ferro, materiale("piastra", (0.02, 0.02, 0.022) if nuova else (0.05, 0.035, 0.028), 0.1, 0.5))
    base = (0.115, 0.11, 0.105) if nuova else (0.16, 0.145, 0.135)
    vesti(freno, materiale("attrito", base, 0.0, 0.9 if nuova else 0.6, immagine=grana("t_attrito", [v ** (1 / 2.2) for v in base], 0.22, 3)))
    vesti(dietro, materiale("lamierino", (0.055, 0.05, 0.05), 0.4, 0.55))
    for o in (ferro, freno, dietro):
        chiudi(o)
    ogg = unisci([ferro, freno, dietro], ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
