"""Vite a brugola del sensore ABS. z=0 = sotto la testa, gambo verso -Z."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comune import sottrai, tornito  # noqa: E402
from minuteria import FASE, ZINCO, filetto, finisci, genera, quote  # noqa: E402

ID = "vite_sensore_ant"


def crea(variante="nuova"):
    q = quote(ID)
    r, p, n = q["diametro_filetto"] / 2, q["passo_filetto"], q["lunghezza"]
    ogg = tornito(ID, [(0, -n), (r - 0.8, -n), *filetto(r, p, -n + FASE - p / 2, -1, -n + FASE), (r - 0.1, 0), (4.8, 0), (5, 0.3), (5, 5.6), (4.6, 6), (0, 6)], 40)
    e = q["chiave_esagonale"] / math.sqrt(3)
    sottrai(ogg, tornito("brugola", [(0, 2.5), (e, 2.5), (e, 8), (0, 8)], 6))
    return finisci(ogg, ZINCO)


if __name__ == "__main__":
    genera(ID, crea)
