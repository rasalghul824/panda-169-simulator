"""Scontrino del portellone: base con due asole e braccio con la finestra, che passa sopra il labbro del paraurti ed entra nella serratura. In sede sulla coda."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from portellone_comune import BASE_SCONTRINO, SU_BRACCIO, SU_FORCHETTA, S_BASE, VITI_SCONTR_P, Z_BARRA  # noqa: E402
from porte import A, IND, M, SU, ZINCATO, asta, finito, fondi, foro, genera, meno, quote, scatola  # noqa: E402
from auto import piastra  # noqa: E402

ID = "scontrino_portellone"


def crea(variante="buono"):
    q = quote(ID)
    s, b, (basso, alto) = q["spessore_braccio"], BASE_SCONTRINO, SU_BRACCIO
    o = scatola(b, b + S_BASE, M - 30.0, M + 30.0, 2706.0, 2743.6, 0.5)
    fine = Z_BARRA + 3.0
    fondi(o, piastra([(2726.0, b + 1.0), (2742.0, b + 1.0), (2756.0, basso), (fine, basso), (fine, alto), (2752.0, alto), (2732.0, 612.0)], (0, M + s / 2, 0), IND, SU, s, 0.4))
    meno(o, [scatola(SU_FORCHETTA - 9.0, SU_FORCHETTA + 9.0, M - 20.0, M + 20.0, Z_BARRA - 20.0, Z_BARRA - 3.0, 0)])       # finestra
    k = q["gioco_fori"]
    for p in VITI_SCONTR_P:                         # asole lungo l'auto
        for z in (-1.5, 0.0, 1.5):
            meno(o, [foro(p + IND * z, SU, 3.0 + k + 0.01 * z, 8)])
    if variante != "buono":
        meno(o, [asta(A(SU_FORCHETTA + h, M + s / 2 + 1.4, Z_BARRA - 10.0), A(SU_FORCHETTA + h, M + s / 2 + 1.4, Z_BARRA + 10.0), 2.2, 16 + h, 0) for h in (-2, 0, 2)])
    return finito(ID, [(o, "acciaio", ZINCATO)])

if __name__ == "__main__":
    genera(ID, crea)
