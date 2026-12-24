"""Coperchio punterie con guarnizione e tappo dell'olio. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ALTO_TESTA, CAMME, DX, P, PLASTICA, SENSORE_FASE_Y, SU, VAPORI_OLIO, VAPORI_OLIO_LUNGO, VITI_COPERCHIO, box, cil, dipingi, fondi, giro, meno, pezzo, piano, scatola, sottrai  # noqa: E402
from auto import bocchettone  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "coperchio_punterie"


def crea(variante="nuovo"):
    q = quote(ID)
    a, m, h, B = q["lunghezza"] / 2, q["larghezza"] / 2, q["altezza"], ALTO_TESTA
    pianta = lambda d: box(-m + d, -a + d, m - d, a - d).buffer(-8).buffer(8)  # noqa: E731
    o = piano(pianta(0.3), B + 2.02, B + h, 5)
    fondi(o, piano(pianta(0.3), B + 2.02, B + 12, 0.3))
    for y in (-130.0, -26.0, 26.0, 130.0):
        fondi(o, scatola(B + h - 4, B + h + 2.5, y - 2, y + 2, -44, 44, 0.8))
    meno(o, [piano(pianta(5.5), B - 5, B + h - 3.2, 3)])
    for z, y in VITI_COPERCHIO:
        fondi(o, cil(P(B + 2.02, y, z), SU, 0, h - 8, 10, 32, 0.4))
    sottrai(o, piano(box(-80, -200, 80, 200).difference(pianta(0.3)), B - 5, B + 80, 0))
    meno(o, [cil(P(B + 8, y, z), SU, 0, 60, 8.4, 32, 0.1) for z, y in VITI_COPERCHIO] + [cil(P(B, y, z), SU, -5, 20, 3.2, 24, 0.1) for z, y in VITI_COPERCHIO])
    meno(o, [cil(CAMME, DX, 160, 190, 20.1, 64, 0.1), cil(P(B + 30, SENSORE_FASE_Y, 0), SU, 0, 40, 8.6, 32, 0.1), cil(P(B + 30, 66, 0), SU, 0, 40, 17.5, 48, 0.1)])
    # Uscita dei vapori d'olio verso la scatola del filtro dell'aria.
    d = quote("tubo_vapori_olio")["diametro_interno"]
    fondi(o, cil(VAPORI_OLIO, SU, -2.0, 1.6, d / 2 + 2.5, 40, 0.3))
    fondi(o, giro(bocchettone(d, VAPORI_OLIO_LUNGO), VAPORI_OLIO, SU, 40))
    meno(o, [cil(VAPORI_OLIO, SU, -8, VAPORI_OLIO_LUNGO + 3, d / 2 - 2, 32, 0.1)])
    anello_ = pianta(1.0).difference(pianta(5.0))
    guarnizione = piano(anello_, B + 0.02, B + 2.0, 0)
    meno(guarnizione, [cil(CAMME, DX, 160, 190, 20.1, 64, 0.1)] + [cil(P(B, y, z), SU, -5, 20, 3.4, 24, 0.1) for z, y in VITI_COPERCHIO])
    tappo = giro([(0, -14), (17, -14), (17, 3.6), (24, 3.6), (25, 4.6), (25, 14), (23, 16), (0, 16)], P(B + h, 66, 0), SU, 48)
    fondi(tappo, scatola(B + h + 14, B + h + 24, 44, 88, -5, 5, 1.5))
    sporco = variante != "nuovo"
    dipingi(o, "plastica", PLASTICA, *([("olio", ((0.10, 0.06, 0.02), 0.0, 0.12), lambda c, n: c[0] < B + 14)] if sporco else []))
    return pezzo(ID, [(o,), (guarnizione, "gomma", ((0.10, 0.035, 0.02), 0.0, 0.7)), (tappo, "tappo", ((0.045, 0.045, 0.05), 0.0, 0.4))])


if __name__ == "__main__":
    genera(ID, crea)
