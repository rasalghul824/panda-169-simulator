"""Faretto fendinebbia: corpo, riflettore, vetro, due orecchie e la spina dietro. In sede; il sinistro lo specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from carrozzeria import A, FARETTO, IND, M, PLASTICA_NERA, VITI_NB, Z_FARETTO, Z_ORECCHIE_NB, asta, finito, fondi, foro, genera, meno, piastra, quote, scatola  # noqa: E402
from auto import giro  # noqa: E402
from carrozzeria import AV, DX, SU  # noqa: E402
from elettrico import presa, trasparente  # noqa: E402

ID = "fendinebbia"


def crea(variante="nuovo"):
    q = quote(ID)
    r, n = q["diametro"] / 2, q["profondita"]
    d, su = FARETTO
    c = A(su, M + d, Z_FARETTO + 1.0)                 # w = 0 dove finisce la cornice; +w = indietro
    corpo = giro([(0, 8), (r, 8), (r, 14), (r - 4, 30), (17, n - 10), (17, n), (0, n)], c, IND, 64)
    fondi(corpo, piastra([(-54, -8), (54, -8), (54, 8), (-54, 8)], A(su, M + d, Z_ORECCHIE_NB), DX, SU, 3, 0.4))
    fondi(corpo, scatola(su - 34, su - 14, M + d - 8, M + d + 8, c.z + n - 18, c.z + n - 2, 1))        # base della presa
    fondi(corpo, presa("F16", 12.0))
    vuoti = [giro([(0, 0), (r - 2.5, 0), (r - 2.5, 15), (r - 6.5, 29), (13, n - 14), (0, n - 14)], c, IND, 64)]
    vuoti += [foro(p, v, quote("vite_autofilettante")["diametro_filetto"] / 2 + 0.4, 8) for p, v in VITI_NB]
    meno(corpo, vuoti)
    specchio = giro([(r - 2.6, 14.9), (r - 6.6, 28.9), (13.1, n - 14.2), (10, n - 14.2), (10, n - 15.4), (12, n - 15.4), (r - 7.6, 28), (r - 3.8, 14.9)], c, IND, 64)
    # Vetro bombato, un poco dentro la cornice.
    vetro = giro([(0, 0.5), (12, 0.9), (24, 2.4), (r - 1, 5), (r, 6), (r, 7.95), (r - 2, 7.95), (24, 5.4), (12, 3.9), (0, 3.5)], c, IND, 64)
    rotto = variante != "nuovo"
    if rotto:
        meno(vetro, [piastra([(-9, -5), (2, -12), (14, -3), (8, 9), (-5, 6)], c - IND * 6, DX, SU, 20, 0), piastra([(8, 7), (22, 20), (24, 19), (12, 5)], c - IND * 6, DX, SU, 20, 0)])
    return finito(ID, [(corpo, "plastica", PLASTICA_NERA), (specchio, "riflettore", ((0.88, 0.88, 0.88), 1.0, 0.1) if not rotto else ((0.25, 0.2, 0.15), 0.6, 0.7)), (vetro, "vetro", trasparente("vetro", (0.85, 0.9, 0.92), 0.3))])


if __name__ == "__main__":
    genera(ID, crea)
