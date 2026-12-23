"""Supporto elastico sopra la scatola del cambio. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import GETTO, GOMMA, LAMIERA, P, SU, TETTO, VITI_SUPPORTO, genera, meno, passante, pezzo, quote, scatola, sottrai  # noqa: E402

ID = "supporto_cambio"


def crea(variante="nuovo"):
    q = quote(ID)
    t, l = TETTO, q["larghezza"]
    base = scatola(t, t + 8, -452, -452 + l, 12, 72, 1.5)
    meno(base, [passante(P(t + 8, -s, z), SU, 4.3, -10, 30) for s, z in VITI_SUPPORTO])
    gomma = scatola(t + 8.02, t + 32, -430, -405, 16, 68, 2.0)
    if variante != "nuovo":
        sottrai(gomma, scatola(t + 17, t + 19.5, -440, -395, 10, 48, 0.1))
    alto = scatola(t + 32.02, t + q["altezza"], -452, -452 + l, 12, 72, 1.5)
    meno(alto, [passante(P(t + 60, -s, z), SU, 5.2, -10, 60) for s, z in VITI_SUPPORTO])
    return pezzo(ID, [(base, "alluminio", GETTO), (gomma, "gomma", GOMMA), (alto, "staffa", LAMIERA)])


if __name__ == "__main__":
    genera(ID, crea)
