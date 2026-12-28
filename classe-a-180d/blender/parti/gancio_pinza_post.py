"""Gancio di filo: dal moncone dell'ammortizzatore all'orecchia alta della pinza appesa. Non e' un pezzo dell'auto. Sistema del disco (blender/freno_post.py)."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import freno_post as R  # noqa: E402
import minuteria as M  # noqa: E402
from comune import chiudi, materiale, rifinisci, vesti  # noqa: E402
from gancio_pinza import liscia  # noqa: E402

ID = "gancio_pinza_post"


def crea(variante="nuovo"):
    r = M.quote(ID)["diametro_filo"] / 2
    ym, zm = R.POSTI["moncone"]
    d = 22 + r + 0.4
    dx, dy, dz = R.POSTI["gancio"]
    x, y = R.POSTI["perni"][0] + dx, R.POSTI["perni"][1] + dy
    z1 = R.POSTI["perno_z"] + dz      # faccia dell'orecchia verso la ruota
    giro = [(218 + 0.035 * (g + 200), ym + d * math.cos(math.radians(g)), zm + d * math.sin(math.radians(g))) for g in range(-200, 101, 20)]
    via = [*giro, (212, ym + 2, zm + d + 4), (196, ym + 34, z1 + 26), (150, y - 34, z1 + 26), (112, y - 6, z1 + 24), (x + 3, y, z1 + 15), (x + 1, y, z1 + 6), (x + 0.5, y, z1 - 6), (x + 0.5, y, z1 - 15), (x + 3.5, y, z1 - 17.5)]
    ogg = M.tubo3d(ID, liscia(via), r, 16)
    vesti(ogg, materiale("acciaio", (0.6, 0.6, 0.6), 1.0, 0.35))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
