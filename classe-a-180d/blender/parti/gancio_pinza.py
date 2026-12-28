"""Gancio di fil di ferro: dalla spira bassa della molla alla pinza appesa. Non e' un pezzo dell'auto. Sistema del disco."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import freno_ant as F  # noqa: E402
import minuteria as M  # noqa: E402
import sospensione_ant as SO  # noqa: E402
from comune import chiudi, materiale, rifinisci, vesti  # noqa: E402
from mathutils import Vector  # noqa: E402

ID = "gancio_pinza"
ANGOLO = 112.0  # dove abbraccia la spira bassa, in gradi da "verso la ruota" ad "avanti"


def liscia(punti, passi=8):
    """Catmull-Rom nello spazio."""
    p = [Vector(q) for q in punti]
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        out += [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (k / passi for k in range(passi))]
    return out + [p[-1]]


def crea(variante="nuovo"):
    r = M.quote(ID)["diametro_filo"] / 2
    m, a = M.quote("molla_ant"), M.quote("ammortizzatore_ant")
    filo, medio, basso = m["diametro_filo"] / 2, (m["diametro_esterno"] - m["diametro_filo"]) / 2, a["distanza_piattello"]
    gx, gy, gz = F.POSTI["gancio"]

    def sulla(raggio, alto):
        g = math.radians(ANGOLO)
        return SO.punto(basso + alto, raggio * math.cos(g), raggio * math.sin(g))

    d = filo + r + 0.25  # giro attorno alla spira
    # la spira a quell'angolo e' gia' salita di poco: si passa sopra il filo e si scende fuori dal piattello
    giro = [sulla(medio + d * math.cos(math.radians(g)), filo + 0.35 + d * math.sin(math.radians(g))) for g in (200, 170, 135, 100, 65, 35)]
    via = [*giro, sulla(medio + 17, 12), sulla(medio + 30, 9), (gx - 38, 0.45 * gy + 60, -128), (gx - 22, gy - 26, gz - 22), (gx - 12, gy - 2, gz - 9), (gx - 5, gy, gz - 3), (gx + 1, gy, gz),
           (gx + 7, gy, gz + 1), (gx + 9.5, gy, gz + 4), (gx + 10, gy, gz + 8), (gx + 10, gy, gz + 16), (gx + 10, gy, gz + 26)]
    ogg = M.tubo3d(ID, liscia(via), r, 16)
    vesti(ogg, materiale("acciaio", (0.6, 0.6, 0.6), 1.0, 0.35))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
