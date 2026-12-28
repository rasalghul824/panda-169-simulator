"""Vite del mozzo posteriore: testa a stella di fuori con la sua flangia. z=0 = sotto la testa, filetto a -Z. Forma da foto."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402
from comune import fondi, tornito  # noqa: E402

ID = "vite_mozzo_post"


def crea(variante="nuova"):
    q = M.quote(ID)
    r, p, n, h, rf = q["diametro_filetto"] / 2, q["passo_filetto"], q["lunghezza"], q["altezza_testa"], q["diametro_flangia"] / 2
    prof = [(0, -n), (r - 1.1, -n), *M.filetto(r, p, -n + M.FASE - p / 2, -20.0, -n + M.FASE)]
    ogg = tornito(ID, [*prof, (r - 0.05, prof[-1][1] + 0.6), (r - 0.05, 0), (rf - 0.4, 0), (rf, 0.4), (rf, 1.8), (0.7 * rf, 3.6), (0, 3.6)], 48)
    fondi(ogg, M.stella(q["diametro_testa"], 2.5, h, 0.5))
    return M.finisci(ogg, M.ZINCO if variante == "nuova" else ((0.35, 0.24, 0.16), 0.3, 0.8))


if __name__ == "__main__":
    M.genera(ID, crea)
