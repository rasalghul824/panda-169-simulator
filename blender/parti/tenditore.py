"""Tenditore eccentrico: rullo folle, bussola col quadro per la chiave, perno filettato. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, DX, LAVORATO, MEZZO_CINGHIA, PLASTICA, SU, TENDITORE, Vector, cil, giro, meno, pezzo, prigioniero  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "tenditore"


def crea(variante="nuovo"):
    q = quote(ID)
    r, m, T = q["diametro"] / 2, q["larghezza"] / 2, Vector((TENDITORE.x, 0, TENDITORE.z))
    rullo = giro([(18, MEZZO_CINGHIA - m), (r - 0.5, MEZZO_CINGHIA - m), (r, MEZZO_CINGHIA - m + 0.5), (r, MEZZO_CINGHIA + m - 0.5), (r - 0.5, MEZZO_CINGHIA + m), (18, MEZZO_CINGHIA + m)], T, DX, 96)
    centro = giro([(4.05, 168.05), (14, 168.05), (14, 190), (17.9, 192), (17.9, 221.4), (17.3, 222), (4.05, 222)], T, DX, 48)
    meno(centro, [cil(T + SU * 11, DX, 214, 230, 2.6, 4, 0), cil(T - SU * 11, DX, 214, 230, 2.6, 4, 0)])
    perno = prigioniero(T + DX * 222, DX, 4.0, 1.25, 11, 222 - 157.5)
    vecchio = variante != "nuovo"
    return pezzo(ID, [(rullo, "rullo", PLASTICA if not vecchio else ((0.13, 0.09, 0.055), 0.1, 0.8)), (centro, "centro", LAVORATO if not vecchio else ((0.42, 0.28, 0.17), 0.8, 0.7)), (perno, "perno", ACCIAIO_SCURO)])


if __name__ == "__main__":
    genera(ID, crea)
