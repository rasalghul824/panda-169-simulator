"""Tubo flessibile del freno posteriore, disteso. z=0 = centro dell'occhiello (pinza), +Z verso l'asse. L'asse dell'occhiello e' X. I capi sono quelli del tubo davanti; niente gommino in mezzo."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import minuteria as M  # noqa: E402
from comune import chiudi, crepe, materiale, rifinisci, tornito, unisci, vesti  # noqa: E402
from tubo_freno_ant import femmina, occhiello  # noqa: E402

ID = "tubo_freno_post"


def crea(variante="nuovo"):
    q = M.quote(ID)
    r, z2 = q["diametro_esterno"] / 2, q["fine_guaina"]
    n = 80
    g = tornito("gomma", [(0, 41.5), *[(r, 41.5 + (z2 - 43.5) * i / n) for i in range(n + 1)], (0, z2 - 2)], 40)
    vecchio = variante != "nuovo"
    if vecchio:
        colore, normali = crepe("t_crepe", 41)
        for d in g.data.uv_layers.active.data:
            d.uv[1] /= 6
        vesti(g, materiale("gomma", (0.05, 0.05, 0.05), 0, 0.85, normali, colore))
    else:
        vesti(g, materiale("gomma", (0.02, 0.02, 0.02), 0, 0.5))
    metallo = materiale("zinco", (0.45, 0.38, 0.30) if vecchio else (0.72, 0.71, 0.66), 1.0, 0.5 if vecchio else 0.28)
    capi = [occhiello(q), femmina(q)]
    for o in capi:
        vesti(o, metallo)
    for o in [g, *capi]:
        chiudi(o)
    ogg = unisci([g, *capi], ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
