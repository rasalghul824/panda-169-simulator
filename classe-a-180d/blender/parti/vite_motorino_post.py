"""Vite del motorino del freno di stazionamento, a testa cilindrica con esagono incassato. z=0 = sotto la testa, filetto a -Z. Forma da foto."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import sottrai, tornito  # noqa: E402

ID = "vite_motorino_post"


def crea(variante="nuova"):
    q = M.quote(ID)
    r, p, n, h, rt = q["diametro_filetto"] / 2, q["passo_filetto"], q["lunghezza"], q["altezza_testa"], q["diametro_testa"] / 2
    prof = [(0, -n), (r - 1.1, -n), *M.filetto(r, p, -n + M.FASE - p / 2, -7.0, -n + M.FASE)]
    ogg = tornito(ID, [*prof, (r - 0.05, prof[-1][1] + 0.6), (r - 0.05, 0), (rt, 0), (rt, h - 0.6), (rt - 0.6, h), (0, h)], 48)
    e = q["chiave_esagonale"] / math.sqrt(3) + 0.05
    sottrai(ogg, tornito("impronta", [(0, h - q["profondita_impronta"]), (e, h - q["profondita_impronta"]), (e, h + 2), (0, h + 2)], 6))
    return M.finisci(ogg, M.ZINCO if variante == "nuova" else ((0.35, 0.24, 0.16), 0.3, 0.8))


if __name__ == "__main__":
    M.genera(ID, crea)
