"""Pistoncino a tazza. z=0 = bordo che spinge la pastiglia, il fondo e' a -Z."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import chiudi, materiale, rifinisci, tornito, uv_cubica, vesti  # noqa: E402

ID = "pistoncino_freno_ant"


def crea(variante="nuovo"):
    q = M.quote(ID)
    r, n, ri, f = q["diametro"] / 2, q["lunghezza"], q["diametro"] / 2 - q["parete"], q["spessore_fondo"]
    ogg = tornito(ID, [(ri + 0.8, 0), (r - 0.8, 0), (r, -0.8), (r, -2.5), (r - 1.4, -3), (r - 1.4, -5.5), (r, -6), (r, -n + 2), (r - 2, -n), (0, -n),
                       (0, -n + f), (ri - 3, -n + f), (ri, -n + f + 3), (ri, -0.8)], 96)
    nuovo = variante == "nuovo"
    if not nuovo:
        uv_cubica(ogg, 30)
    vesti(ogg, materiale("cromo", (0.75, 0.75, 0.77) if nuovo else (0.5, 0.4, 0.35), 1.0 if nuovo else 0.4, 0.15 if nuovo else 0.6))
    chiudi(ogg)
    rifinisci(ogg)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
