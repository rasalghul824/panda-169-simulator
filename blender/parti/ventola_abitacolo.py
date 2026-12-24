"""Ventola dell'abitacolo: motore con flangia e girante a gabbia. In sede."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import A, ACCIAIO, ASSE_V, DX, GIOCO, IND, PLASTICA_NERA, SU, VITI_VENTOLA, Y_FLANGIA_V, Y_VENTOLA, asta, finito, fondi, foro, genera, giro, meno, piastra, quote, scatola  # noqa: E402

ID = "ventola_abitacolo"


def crea(variante="nuova"):
    q = quote(ID)
    r, rm = q["diametro"] / 2, q["diametro_motore"] / 2
    y0, y1 = Y_VENTOLA
    c = A(ASSE_V[0], 0, ASSE_V[1])
    girante = giro([(r - 9, y0), (r, y0), (r, y1), (r - 9, y1)], c, DX, 80)
    denti = []
    for k in range(40):
        for d, rr in ((0.0, r - 12), (0.32, r - 12), (0.32, r + 4), (0.86, r + 4), (0.86, r - 12)):
            a = 2 * math.pi * (k + d) / 40
            denti.append((rr * math.cos(a), rr * math.sin(a)))
    meno(girante, [piastra(denti, c + DX * (y0 + 5), IND, SU, y1 - y0 - 7.5, 0)])
    fondi(girante, giro([(4.2, y1 - 2.6), (r - 0.4, y1 - 2.6), (r - 0.4, y1 - 0.1), (4.2, y1 - 0.1)], c, DX, 80))
    fondi(girante, giro([(4.2, y1 - 24), (9, y1 - 24), (10, y1 - 1), (4.2, y1 - 1)], c, DX, 40))
    f = Y_FLANGIA_V
    corpo = giro([(rm - 3, f), (75, f), (75, f + 4), (rm + 4, f + 4), (rm + 2, f + 34), (rm - 3, f + 34)], c, DX, 80)
    for p, v in VITI_VENTOLA:
        fondi(corpo, asta(p - DX * (4 + GIOCO), p - DX * GIOCO, 9.0, 32, 0.3))
        meno(corpo, [foro(p, v, quote("vite_riscaldatore")["diametro_filetto"] / 2 + 0.4, 8)])
    fondi(corpo, scatola(ASSE_V[0] + 46, ASSE_V[0] + 66, f + 1, f + 24, ASSE_V[1] - 14, ASSE_V[1] + 14, 1.0))      # presa della spina
    meno(corpo, [asta(c + DX * (f - 5), c + DX * (f + 60), rm - 2.6, 64, 0.1)])
    motore = giro([(0, y1 - 22), (4, y1 - 22), (4, f - 4), (9, f - 3.5), (9, f), (rm - 3.2, f), (rm - 3.2, f + 58), (rm - 7, f + 62), (10, f + 62), (10, f + 66), (0, f + 66)], c, DX, 64)
    vecchia = variante != "nuova"
    return finito(ID, [(girante, "girante", PLASTICA_NERA if not vecchia else ((0.20, 0.17, 0.12), 0.0, 0.95)), (corpo, "corpo", PLASTICA_NERA), (motore, "motore", ACCIAIO if not vecchia else ((0.27, 0.15, 0.08), 0.4, 0.9))])


if __name__ == "__main__":
    genera(ID, crea)
