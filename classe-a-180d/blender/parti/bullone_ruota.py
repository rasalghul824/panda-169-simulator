"""Bullone ruota M14x1,5 a sede sferica. z=0 = dove finisce la sfera e comincia il gambo, filetto a -Z, testa a +Z."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import fondi, sottrai, tornito  # noqa: E402

ID = "bullone_ruota"


def crea(variante="nuovo"):
    q = M.quote(ID)
    r, p, n, rs, rc = q["diametro_filetto"] / 2, q["passo_filetto"], q["lunghezza"], q["raggio_sfera"], q["diametro_collare"] / 2
    testa = q["lunghezza_totale"] - n
    cz = math.sqrt(rs * rs - r * r)
    raggi = [r + (rc - r) * k / 10 for k in range(11)]
    sfera = [(x, cz - math.sqrt(rs * rs - x * x)) for x in raggi]
    h = sfera[-1][1]
    prof = [(0, -n), (r - 1.3, -n), *M.filetto(r, p, -n + M.FASE - p / 2, -1.6, -n + M.FASE)]
    ogg = tornito(ID, [*prof, (r - 0.05, prof[-1][1] + 0.6), *sfera, (rc, h + 1.6), (rc - 1, h + 2.4), (9.0, h + 3.4), (0, h + 3.4)], 64)
    fondi(ogg, M.esagono(q["chiave"], h + 1.0, testa))
    sottrai(ogg, tornito("incavo", [(0, testa - 1.2), (5.2, testa - 1.2), (6.2, testa + 1), (0, testa + 1)], 48))
    return M.finisci(ogg, M.ZINCO if variante == "nuovo" else ((0.35, 0.24, 0.16), 0.3, 0.8))


if __name__ == "__main__":
    M.genera(ID, crea)
