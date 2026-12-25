"""Motorino del tergicristallo (N15) con riduttore e manovella. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import ACCIAIO, ALLUMINIO, N15, ZINCO, Terna, fondi, finito, genera, presa, quote, sottrai, tondo  # noqa: E402

ID = "motorino_tergicristallo"


def crea(variante="nuovo"):
    q, t = quote(ID), N15                 # u = sinistra, v = su, w = avanti
    r, n = q["diametro"] / 2, q["lunghezza"]
    motore = t.cil((-6, 0, 0), (n - 78, 0, 0), r, 56, 3)
    fondi(motore, t.cil((n - 80, 0, 0), (n - 70, 0, 0), 14, 32, 1.5))
    fondi(motore, presa("N15", 14))
    qui = Terna(t.p(-44, 0, 0), t.u, t.w)
    cassa = qui.lastra(tondo(37.9, 34, 12), -20, 20, 2)
    perno = t.cil((-46, 20.05, 0), (-46, 56, 0), 6, 32, 0.8)
    manovella = t.box(-54, -6, 44, 49, -8, 8, 0.6)
    sottrai(manovella, t.cil((-46, 30, 0), (-46, 60, 0), 6.05, 32, 0))
    return finito(ID, [(motore, "motore", ((0.35, 0.35, 0.36), 0.9, 0.4) if variante == "nuovo" else ((0.27, 0.15, 0.08), 0.5, 0.85)), (cassa, "cassa", ALLUMINIO), (perno, "perno", ACCIAIO), (manovella, "manovella", ZINCO)])


if __name__ == "__main__":
    genera(ID, crea)
