"""Ugello del lavalunotto: cupola sopra il lunotto, due alette, attacco del tubo verso dentro. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import portellone_comune as T  # noqa: E402
from porte import A, Dietro, IND, M, PLASTICA_NERA, asta, box, finito, fondi, genera, meno, quote, ritaglio, scatola, tondo, z_portellone  # noqa: E402

ID = "ugello_lavalunotto"


def crea(variante="buono"):
    q = quote(ID)
    su, r, m = T.UGELLO_P, q["diametro_attacco"] / 2, q["larghezza"] / 2
    z = z_portellone(su, 0.0)
    base = ritaglio(Dietro, tondo(box(-m, su - 4.6, m, su + 9.0), 4.0), -2.4, -0.15)
    fondi(base, ritaglio(Dietro, tondo(box(-m + 2.0, su - 3.2, m - 2.0, su + 7.0), 3.0), -6.0, -2.0))
    fondi(base, asta(A(su, M, z - 5.5), A(su, M, z + 1.5), 3.4, 28, 0))
    fondi(base, asta(A(su, M, z - 17.0), A(su, M, z - 1.0), r, 28, 0.3))
    fondi(base, asta(A(su, M, z - 14.5), A(su, M, z - 13.0), r + 0.2, 28, 0.4))
    for v in (-1, 1):                               # alette elastiche: piu' larghe del foro, dietro la lamiera
        fondi(base, scatola(su - 1.2, su + 1.2, *sorted((M + v * 2.5, M + v * 4.9)), z - 5.4, z - 1.9, 0.3))
    if variante == "buono":                         # il getto, che guarda in basso il vetro
        meno(base, [asta(A(su - 9.0, M, z + 3.6), A(su + 1.0, M, z + 3.6), 0.7, 12, 0)])
    return finito(ID, [(base, "plastica", PLASTICA_NERA)])


if __name__ == "__main__":
    genera(ID, crea)
