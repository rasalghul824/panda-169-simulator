"""Grano con esagono incassato che chiude il foro dello scatto. y=0 = faccia esterna, filetto verso -Y."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import DX, giro, pezzo, quote, genera, sottrai  # noqa: E402
from minuteria import ZINCO, gambo  # noqa: E402

ID = "tappo_scatto"


def crea(variante="nuovo"):
    q = quote(ID)
    r, n = q["diametro_filetto"] / 2, q["lunghezza_filetto"]
    f = gambo(r, q["passo_filetto"], n)
    o = giro([(0, -n), *f[:-1], (f[-1][0], 0), (0, 0)], (0, 0, 0), DX, 48)
    e = q["chiave"] / 1.7321
    sottrai(o, giro([(0, -4.5), (e, -4.0), (e, 2), (0, 2)], (0, 0, 0), DX, 6))
    return pezzo(ID, [(o, "zinco", ZINCO)])


if __name__ == "__main__":
    genera(ID, crea)
