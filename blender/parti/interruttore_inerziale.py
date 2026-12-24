"""Interruttore che toglie corrente alla pompa in un urto. In sede, sotto il sedile di guida."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from alimentazione import A, GIU, INERZIALE, PLASTICA_SCURA, SU, asta, blocco, finito, fondi, genera, meno, quote, giro  # noqa: E402
from elettrico import presa  # noqa: E402

ID = "interruttore_inerziale"


def crea(variante="nuovo"):
    q = quote(ID)
    m, h, rp = q["larghezza"] / 2, q["altezza"], q["diametro_pulsante"] / 2
    I = INERZIALE
    o = blocco((I.x - h / 2, I.y, I.z), (h / 2, m, m), 3.0)
    fondi(o, blocco((I.x - 2, I.y, I.z), (2, m + 14, 12), 0.8))     # base con le due orecchie
    cima = I + SU * h
    meno(o, [asta(cima + GIU * 14, cima + SU * 3, rp + 0.2, 40, 0.1)] + [asta((I.x + 4, I.y + v * (m + 8), I.z), (I.x - 8, I.y + v * (m + 8), I.z), 2.6, 24, 0.1) for v in (-1, 1)])
    fondi(o, presa("I50", 9))
    esce = 1.0 if variante == "nuovo" else 9.0                     # scattato: il pulsante sale
    p = asta(cima + GIU * (13.9 - (esce - 1.0)), cima + SU * esce, rp, 40, 0.8)
    return finito(ID, [(o, "scatola", PLASTICA_SCURA), (p, "pulsante", ((0.75, 0.10, 0.04), 0.0, 0.45))])


if __name__ == "__main__":
    genera(ID, crea)
