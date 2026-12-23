"""Tappo di scarico con rondella di rame. z=0 = appoggio della rondella, gambo verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, RAME, fondi, pezzo  # noqa: E402
from comune import interseca, tornito  # noqa: E402
from minuteria import FASE, esagono, filetto, genera, quote  # noqa: E402

ID = "tappo_coppa"


def crea(variante="nuovo"):
    q = quote(ID)
    r, p, n, rf = q["diametro_filetto"] / 2, q["passo_filetto"], q["lunghezza"], q["diametro_flangia"] / 2
    f = filetto(r, p, -n + FASE - p / 2, -0.5, -n + FASE)
    f = [v for v in f if v[1] < -0.2]
    profilo = [(0, -n), (r - 1.1, -n), *f, (r - 1.0, 1.55), (rf - 1, 1.55), (rf - 0.6, 2), (rf - 0.6, 3.4), (0, 3.4)]
    o = tornito("tappo", profilo, 48)
    testa = esagono(q["chiave"], 2.5, q["altezza_testa"])
    if variante != "nuovo":
        interseca(testa, tornito("tondo", [(0, 0), (q["chiave"] / 2 + 0.25, 0), (q["chiave"] / 2 + 0.25, 20), (0, 20)], 48))
    fondi(o, testa)
    rondella = tornito("rondella", [(r + 0.1, 0.02), (rf, 0.02), (rf, 1.5), (r + 0.1, 1.5)], 48)
    return pezzo(ID, [(o, "acciaio", ACCIAIO_SCURO), (rondella, "rame", RAME)])


if __name__ == "__main__":
    genera(ID, crea)
