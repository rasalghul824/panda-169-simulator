"""Elettrovalvola che lascia passare i vapori verso l'aspirazione. Due attacchi in linea e la spina. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from alimentazione import ATTACCO, DX, GIU, MEZZA_V, PLASTICA_SCURA, SU, SX, VALVOLA, asta, blocco, bocchettone, dipingi, fondi, genera, giro, meno, pezzo, quote  # noqa: E402

ID = "valvola_vapori"


def crea(variante="nuova"):
    q = quote(ID)
    d, m, corpo = q["diametro_attacco"], q["larghezza"] / 2, MEZZA_V - ATTACCO
    V, h = VALVOLA, q["altezza"]
    o = giro([(0, -corpo + 0.0), (m - 3, -corpo), (m, -corpo + 3), (m, corpo - 3), (m - 3, corpo), (0, corpo)], V, DX, 64)
    # L'ingombro in altezza e' il corpo: la spina sta di fianco, inclinata verso l'alto davanti.
    fondi(o, blocco((V.x + 6, V.y, V.z + m - 9), (12, 9, 9), 1.0))
    for v in (DX, SX):
        fondi(o, giro(bocchettone(d, ATTACCO + 2), V + v * (corpo - 2), v, 32))
    meno(o, [asta(V + v * (corpo - 6), V + v * (MEZZA_V + 4), d / 2 - 1.5, 24, 0.1) for v in (DX, SX)])
    meno(o, [blocco((V.x + 6, V.y, V.z + m), (9.5, 6.5, 7), 0.4)])
    aperta = variante != "nuova"
    dipingi(o, "plastica", PLASTICA_SCURA, *([("morchia", ((0.16, 0.10, 0.04), 0.0, 0.9), lambda c, n: abs(c[1] - V.y) > corpo + 1)] if aperta else []))
    return pezzo(ID, [(o,)])


if __name__ == "__main__":
    genera(ID, crea)
