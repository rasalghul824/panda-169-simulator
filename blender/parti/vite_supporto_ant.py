"""Vite flangiata che fissa il supporto al montante. z=0 = punta, la testa e' a -Z."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comune import carica, esporta, fondi, materiale, rifinisci, scena_vuota, tornito, vesti  # noqa: E402

ID = "vite_supporto_ant"


def crea(variante="nuova"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    r, p, n, rf = q["diametro_filetto"] / 2, q["passo_filetto"], q["lunghezza"], q["diametro_flangia"] / 2
    profilo = [(0, 0), (r - 1.2, 0), (r - 0.61 * p, -1)]
    for i in range(int((n - 3) / p)):
        profilo += [(r, -1 - (i + 0.5) * p), (r - 0.61 * p, -1 - (i + 1) * p)]
    ogg = tornito(ID, profilo + [(r, -n + 1.2), (r, -n), (rf - 0.4, -n), (rf, -n - 0.4), (rf, -n - 1.6), (0.72 * rf, -n - 2.6), (0, -n - 2.6)], 48)
    e, h = q["chiave"] / math.sqrt(3), q["altezza_testa"]
    fondi(ogg, tornito("testa", [(0, -n - 1.5), (e, -n - 1.5), (e, -n - h + 1), (e - 1.4, -n - h), (0, -n - h)], 6))
    vesti(ogg, materiale("zinco", (0.70, 0.66, 0.52), 1.0, 0.32))
    rifinisci(ogg)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
