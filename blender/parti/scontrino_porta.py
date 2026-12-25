"""Scontrino della porta: piastra con due fori larghi e braccio con la finestra, dove si aggancia la forchetta. In sede sul montante centrale destro; dietro e' lo stesso, spostato."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import A, AV, FACCIA_SCONTRINO, GIOCO, SU_BARRA, S_SCONTRINO, VITI_SCONTRINO, Y_BARRA, ZINCATO, asta, finito, fondi, foro, genera, meno, quote, scatola  # noqa: E402

ID = "scontrino_porta"


def crea(variante="buono"):
    q = quote(ID)
    f, s = FACCIA_SCONTRINO, q["spessore_braccio"] / 2
    o = scatola(343.0, 397.0, 64.0, 92.0, f - S_SCONTRINO - GIOCO, f - GIOCO, 0.5)
    fondi(o, scatola(SU_BARRA - s, SU_BARRA + s, 64.0, Y_BARRA + 4.0, 1293.0, f - 0.4, 0.4))
    meno(o, [scatola(SU_BARRA - 20, SU_BARRA + 20, 71.5, Y_BARRA - 4.0, 1300.0, 1322.0, 0)])     # finestra
    if variante != "buono":                         # solco lasciato da una porta che scende
        meno(o, [asta(A(SU_BARRA + s + 1.2, 60.0, 1308.0 + k), A(SU_BARRA + s + 1.2, 99.0, 1308.0 + k), 2.2, 16 + k, 0) for k in (-3, 0, 3)])
    k = q["gioco_fori"]
    for p in VITI_SCONTRINO:                        # si sposta nei quattro versi
        meno(o, [foro(p, AV, 4.0 + k, 8)])
    return finito(ID, [(o, "acciaio", ZINCATO)])


if __name__ == "__main__":
    genera(ID, crea)
