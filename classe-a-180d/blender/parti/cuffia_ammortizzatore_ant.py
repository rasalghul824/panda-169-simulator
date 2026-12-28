"""Cuffia parapolvere a soffietto. z=0 = spallamento dello stelo; in alto calza sulla tazza del supporto, in basso arriva al collo del piattello."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import minuteria as M  # noqa: E402
from comune import chiudi, estruso, materiale, posa, rifinisci, sottrai, tornito, vesti  # noqa: E402
from mathutils import Euler  # noqa: E402

ID = "cuffia_ammortizzatore_ant"
LABBRO = -35.3  # bordo alto: appena sotto il cuscinetto


def crea(variante="nuova"):
    q = M.quote(ID)
    s, n = q["spessore"], int(q["pieghe"])
    ra, rb, ea, eb = q["diametro_interno_alto"] / 2 + 0.05, q["diametro_interno_basso"] / 2, q["diametro_esterno_alto"] / 2, q["diametro_esterno"] / 2
    fondo = LABBRO - q["lunghezza"]
    z0, z1 = LABBRO - 14, fondo + 14
    p = (z0 - z1) / n

    def largo(k):  # raggio esterno della piega: si allarga scendendo
        return ea + (eb - ea) * k / n

    dentro = [(ra, LABBRO), (ra, LABBRO - 9)]
    fuori = [(ra + s, LABBRO), (ra + s, LABBRO - 8.4)]
    for i in range(n):
        dentro += [(max(ra, largo(i) - s - 5.0), z0 - i * p), (largo(i + 0.5) - s * 1.3, z0 - (i + 0.5) * p)]
        fuori += [(largo(i) - 4.6, z0 - i * p), (largo(i + 0.5), z0 - (i + 0.5) * p)]
    dentro += [(eb - s - 5.5, z1), (rb, z1 - 4), (rb, fondo)]
    fuori += [(eb - 4.6, z1), (rb + s, z1 - 4.6), (rb + s, fondo)]
    ogg = tornito(ID, dentro + fuori[::-1], 96)
    if variante == "strappata":
        strappo = [(-17, 1), (-9, 5.5), (0, 3), (8, 6.5), (18, 0), (10, -4.5), (1, -8), (-8, -4)]
        sottrai(ogg, posa(estruso("strappo", [(x, y * 2.4) for x, y in strappo], 5, 70), (0, 0, z0 - 4.6 * p), Euler((math.radians(90), 0, math.radians(75)))))
    vesti(ogg, materiale("plastica", (0.025, 0.025, 0.027) if variante == "nuova" else (0.1, 0.1, 0.09), 0, 0.55))
    chiudi(ogg)
    rifinisci(ogg, 40)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
