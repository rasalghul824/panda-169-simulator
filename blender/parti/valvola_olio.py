"""Valvola di pressione dell'olio: pistoncino, molla, tappo. Assi del motore, in sede nella pompa."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, FONDO_VALVOLA, VERSO_VALVOLA, LAVORATO, VALVOLA_OLIO, Vector, giro, math, pezzo, tubo  # noqa: E402
from minuteria import ZINCO, gambo, genera, quote  # noqa: E402
from comune import fondi  # noqa: E402

ID = "valvola_olio"


def crea(variante="buona"):
    q = quote(ID)
    r, n = q["diametro_filetto"] / 2, q["lunghezza_filetto"]
    p, rp = VALVOLA_OLIO, q["diametro_pistoncino"] / 2
    tappo = giro([(0, -n), *gambo(r, q["passo_filetto"], n), (r + 3.6, 0.05), (r + 3.6, 1.6), (0, 1.6)], p, VERSO_VALVOLA, 48)
    fondi(tappo, giro([(0, 1.0), (q["chiave"] / math.sqrt(3), 1.0), (q["chiave"] / math.sqrt(3), 7.0), (0, 7.0)], p, VERSO_VALVOLA, 6))
    s0 = -FONDO_VALVOLA + (0.1 if variante == "buona" else 3.0)      # chiusa sta in fondo, bloccata resta indietro
    pistone = giro([(0, s0), (rp - 0.6, s0), (rp, s0 + 0.6), (rp, s0 + 14.0), (rp - 1.4, s0 + 14.0), (rp - 1.4, s0 + 3.0), (0, s0 + 3.0)], p, VERSO_VALVOLA, 48)
    f, a, z = 0.55, s0 + 3.1, -n - 0.1
    lunga, giri, rm = z - a - 2 * f, 8, rp - 1.4 - 0.35 - f
    molla = tubo([p + VERSO_VALVOLA * (a + f + lunga * t / giri) + Vector((rm * math.cos(2 * math.pi * t), rm * math.sin(2 * math.pi * t), 0)) for t in (giri * k / 160 for k in range(161))], f, 8)
    return pezzo(ID, [(tappo, "tappo", ZINCO), (pistone, "pistoncino", LAVORATO), (molla, "molla", ACCIAIO_SCURO)])


if __name__ == "__main__":
    genera(ID, crea)
