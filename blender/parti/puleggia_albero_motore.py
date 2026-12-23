"""Puleggia smorzatrice dei servizi: mozzo, anello di gomma, corona a quattro gole con ruota fonica. Assi del motore."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, BIANCO, DX, GOMMA, MEZZO_SERVIZI, Matrix, P, VITI_PULEGGIA, cil, fetta, giro, meno, passante, pezzo, scatola, sottrai  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "puleggia_albero_motore"


def crea(variante="nuova"):
    q = quote(ID)
    r, y0, y1 = q["diametro"] / 2, 222.05, 222.05 + q["spessore"]
    mozzo = giro([(16.6, y0), (33.5, y0), (33.5, 226), (58, 226.5), (58, 254), (51, 254), (51, 232), (16.6, 230)], (0, 0, 0), DX, 96)
    meno(mozzo, [passante(P(a, 230, c), DX, 4.2, -10, 20) for a, c in VITI_PULEGGIA] + [cil(P(a, 230, c), DX, 0, 20, 9.6, 32, 0.1) for a, c in VITI_PULEGGIA])
    gole, p = [], 3.56
    for k in range(int(q["gole"])):
        c = MEZZO_SERVIZI + (k - 1.5) * p
        gole += [(r, c - 1.45), (r - 2.9, c - 0.35), (r - 2.9, c + 0.35), (r, c + 1.45)]
    anello_ = giro([(62, 226.5), (r, 226.5), *gole, (r, y1 - 0.5), (r - 0.5, y1), (62, y1)], (0, 0, 0), DX, 116)
    # Ruota fonica: denti sul bordo verso il motore, con due denti mancanti.
    n = int(q["denti_fonica"]) + 2
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        if k == n - 1:
            continue
        sottrai(anello_, _vano(a, r, 2.0 if k != n - 2 else 9.8))
    gomma = giro([(58.02, 227), (61.98, 227), (61.98, 253), (58.02, 253)], (0, 0, 0), DX, 96)
    if variante != "nuova":
        anello_.data.transform(Matrix.Translation((0, 0, 0.003)))
    tacca = scatola(64, 73, y1 + 0.02, y1 + 0.6, -1, 1, 0)
    return pezzo(ID, [(mozzo, "mozzo", ACCIAIO_SCURO), (gomma, "gomma", GOMMA if variante == "nuova" else ((0.10, 0.075, 0.055), 0.0, 0.95)), (anello_, "corona", ACCIAIO_SCURO), (tacca, "tacca", BIANCO)])


def _vano(a, r, largo):
    e, t = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    m = largo * 0.95
    return fetta([(e[0] * d + t[0] * k, e[1] * d + t[1] * k) for d, k in ((r - 3.5, -m), (r + 3, -m), (r + 3, m), (r - 3.5, m))], 220, 231, 0)


if __name__ == "__main__":
    genera(ID, crea)
