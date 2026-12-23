"""Cinghia a quattro nervature tra albero motore e alternatore (auto senza climatizzatore). Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import GOMMA, MEZZO_SERVIZI, RUOTE_SERVIZI, anello_chiuso, percorso, rifinisci, vesti  # noqa: E402
from comune import materiale  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "cinghia_servizi"


def crea(variante="nuova"):
    q = quote(ID)
    m, n, passo = q["larghezza"] / 2, int(q["nervature"]), 3.56
    sezione = []
    for k in range(n):
        c = (k - (n - 1) / 2) * passo
        sezione += [(c - 1.35, 0.05), (c - 0.3, -2.6), (c + 0.3, -2.6), (c + 1.35, 0.05)]
    sezione = [(-m, 0.05), *sezione, (m, 0.05), (m, q["spessore"] - 2.6), (-m, q["spessore"] - 2.6)]
    linea = percorso(RUOTE_SERVIZI, 4.0)
    o = anello_chiuso(ID, [[(u + a * d, MEZZO_SERVIZI + y, z + c * d) for y, d in sezione] for u, z, a, c in linea])
    vesti(o, materiale("gomma", *(GOMMA if variante == "nuova" else ((0.085, 0.075, 0.065), 0.0, 0.95))))
    rifinisci(o, 35)
    return o


if __name__ == "__main__":
    genera(ID, crea)
