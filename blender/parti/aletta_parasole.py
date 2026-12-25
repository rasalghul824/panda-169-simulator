"""Aletta parasole destra, ripiegata contro il cielo: tavoletta, perno fuori, gancio dentro. In sede; la sinistra la specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import A, CHIARO, DX, M, RIVESTIMENTO, SU, asta, finito, fondi, foro, genera, lin, meno, quote, scatola, tra  # noqa: E402
from rivestimenti import D_GANCIO, D_PERNO, S_BASE, VITI_ALETTA, Z_ALETTA, sotto_cielo  # noqa: E402

ID = "aletta_parasole"


def crea(variante="buona"):
    q = quote(ID)
    w, h, s = q["larghezza"], q["altezza"], q["spessore"]
    d0 = (D_PERNO + D_GANCIO - w) / 2
    z0 = Z_ALETTA + 14.0                            # l'asse sta davanti, la tavoletta si ripiega indietro
    cala = 26.0 if variante != "buona" else 0.0

    def faccia(g):
        return [[A(sotto_cielo(z, d) - g - cala * (z - z0) / h - 3.0 * (abs((z - z0) / h - 0.5) * 2) ** 8 * (1 if g < 12 else -1), M + d, z) for z in lin(z0, z0 + h, 13)] for d in lin(d0, d0 + w, 15)]

    o = tra(faccia(9.0), faccia(9.0 + s))
    voci = [(o, "tavoletta", CHIARO)]
    p, g = VITI_ALETTA
    asse = -p.x - 6.0                               # altezza del perno
    for v, nome, verso in ((p, "perno", -1), (g, "gancio", 1)):
        b = scatola(-v.x + 0.05, -v.x + S_BASE, v.y - 15.0, v.y + 15.0, v.z - 11.0, v.z + 11.0, 0.6)
        meno(b, [foro(v, SU, 2.75, 9)])
        fondi(b, scatola(asse - 4.0, -v.x + 1.0, v.y + verso * 15.0 - 3.0, v.y + verso * 15.0 + 3.0, v.z + 6.0, v.z + 12.6, 0.8))
        voci.append((b, nome, RIVESTIMENTO))
    return finito(ID, voci)


if __name__ == "__main__":
    genera(ID, crea)
