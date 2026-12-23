"""Candela M12: corpo, isolante, elettrodi. z=0 = sede sulla testata, corpo verso +Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import CERAMICA, LAVORATO, chiudi, estruso, fondi, pezzo, sottrai, vesti  # noqa: E402
from comune import materiale, tornito  # noqa: E402
from minuteria import FASE, esagono, filetto, genera, quote  # noqa: E402

ID = "candela"


def crea(variante="nuova"):
    q = quote(ID)
    r, p, n = q["diametro_filetto"] / 2, q["passo_filetto"], q["lunghezza_filetto"]
    f = filetto(r, p, -n + FASE - p / 2, -1.2, -n + FASE)
    corpo = tornito("corpo", [(3.9, -n), (r - 1.1, -n), *f, (r - 0.8, 0.02), (8.8, 0.02), (8.8, 2.2), (7.6, 3), (7.6, 15), (6.9, 17), (5.05, 17), (5.05, 6), (3.9, 3)], 48)
    dado_ = esagono(q["chiave"], 4.5, 13)
    sottrai(dado_, tornito("v", [(0, 0), (7.0, 0), (7.0, 30), (0, 30)], 48))
    fondi(corpo, dado_)
    usura = {"nuova": 0.0, "nera": 0.0}.get(variante, 0.7)
    punta = n + q["sporgenza_scintilla"]
    isolante = tornito("isolante", [(1.3, -n - 1.2), (1.9, -n - 1.0), (3.1, -4), (3.85, 0), (3.85, 3.2), (5.0, 6.2), (5.0, 22)] + [v for k in range(4) for v in ((5.0, 23 + 3 * k), (4.5, 23.6 + 3 * k), (4.5, 25.0 + 3 * k), (5.0, 25.6 + 3 * k))] + [(5.0, 44), (4.2, 46), (1.3, 46)], 48)
    centrale = tornito("centrale", [(0, -punta + usura), (1.1 - usura, -punta + usura), (1.25, -punta + 0.6 + usura), (1.25, 46.05), (3.2, 46.05), (3.2, 53), (2.2, 54.5), (0, 54.5)], 32)
    fuori = punta + q["distanza_elettrodi"]
    massa = [estruso("massa", [(-1.2, -1.3), (r - 1.6, -1.3), (r - 1.6, 1.3), (-1.2, 1.3)], -fuori - 1.3, -fuori), estruso("gamba", [(r - 2.9, -1.3), (r - 1.6, -1.3), (r - 1.6, 1.3), (r - 2.9, 1.3)], -fuori - 0.4, -n + 0.6)]
    fondi(massa[0], massa[1])
    fondi(corpo, massa[0])
    naso = {"nuova": ((0.55, 0.40, 0.27), 0.0, 0.7), "nera": ((0.02, 0.02, 0.02), 0.0, 0.95)}.get(variante, ((0.62, 0.55, 0.47), 0.0, 0.8))
    vesti(isolante, materiale("ceramica", *CERAMICA))
    chiudi(isolante)
    isolante.data.materials.append(materiale("naso", *naso))
    for poli in isolante.data.polygons:
        if poli.center.z < 0:
            poli.material_index = 1
    return pezzo(ID, [(corpo, "acciaio", LAVORATO if variante != "nera" else ((0.13, 0.13, 0.13), 0.7, 0.7)), (isolante,), (centrale, "elettrodo", LAVORATO)])


if __name__ == "__main__":
    genera(ID, crea)
