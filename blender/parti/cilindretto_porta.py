"""Cilindretto della porta davanti destra: testa fissa accanto alla maniglia, blocchetto, molletta, asta che scende alla serratura. In sede; il sinistro lo specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import A, CILINDRETTO, DX, Fianco, PLASTICA_NERA, QSP, ZINCATO, asta, box, finito, fondi, foro, genera, meno, pelle, quote, ritaglio, scatola, tondo  # noqa: E402

ID = "cilindretto_porta"


def crea(variante="buono"):
    q = quote(ID)
    z, su, za = CILINDRETTO
    y, r = pelle(z, su), q["diametro"] / 2
    testa = ritaglio(Fianco, tondo(box(1292.5, 714.0, 1323.0, 742.0), 9.0), -15.0, -0.2)
    meno(testa, [foro(A(su, y, z), DX, r + 0.15, 30)])
    fondo = y + 14.0 - q["lunghezza"]
    corpo = asta(A(su, fondo, z), A(su, y + 14.0, z), r, 40, 0.5)
    meno(corpo, [scatola(su - 0.9, su + 0.9, y + 2.0, y + 20.0, z - 4.2, z + 4.2, 0), asta(A(su, y - 5.6, z), A(su, y - 3.4, z), 30.0, 40, 0)])
    fondi(corpo, asta(A(su, y - 7.0, z), A(su, y - 2.0, z), r - 1.2, 40, 0))
    # Levetta in fondo, l'asta ci si aggancia.
    fondi(corpo, scatola(su - 5.0, su + 5.0, fondo - 2.0, fondo + 1.0, z - 5.0, z + 5.0, 0.4))
    molletta = asta(A(su, y - 5.4, z), A(su, y - 3.6, z), r + 2.4, 40, 0.2)
    meno(molletta, [asta(A(su, y - 9.0, z), A(su, y, z), r - 1.05, 40, 0), scatola(su - 30.0, su - r + 3.0, y - 9.0, y, z - 30.0, z + 30.0, 0)])
    giu = 325.0 + QSP["altezza"] + 0.2
    lunga = asta(A(giu, fondo - 3.8, za), A(su - 1.0, fondo - 3.8, za), 1.6, 16, 0.3)
    return finito(ID, [(testa, "testa", PLASTICA_NERA), (corpo, "corpo", ZINCATO if variante == "buono" else ((0.35, 0.30, 0.24), 0.6, 0.8)), (molletta, "molletta", ZINCATO), (lunga, "asta", ZINCATO)])


if __name__ == "__main__":
    genera(ID, crea)
