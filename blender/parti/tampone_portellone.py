"""Tampone destro del portellone: testa di gomma e gambo filettato, avvitato nella mensolina della coda. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import portellone_comune as T  # noqa: E402
from auto import giro  # noqa: E402
from minuteria import gambo  # noqa: E402
from porte import A, IND, M, asta, finito, fondi, genera, quote  # noqa: E402

ID = "tampone_portellone"


def crea(variante="buono"):
    q = quote(ID)
    su, d = T.TAMPONE_P
    p, r = A(su, M + d, T.Z_TAMPONE), q["diametro_filetto"] / 2
    alto = min(T.dentro(su + 8.0, d + 9.0), T.dentro(su, d + 11.0)) - p.z - 0.4 - (0 if variante == "buono" else 5.0)
    o = giro([*gambo(r, q["passo_filetto"], q["lunghezza"]), (r - 0.8, 0.1), (q["diametro"] / 2 - 0.6, 0.1), (q["diametro"] / 2, 0.7), (q["diametro"] / 2, alto - 6.0), (q["diametro"] / 2 - 1.5, alto - 1.5), (q["diametro"] / 2 - 4.0, alto), (0, alto), (0, -q["lunghezza"])], p, IND, 40)
    return finito(ID, [(o, "gomma", ((0.05, 0.05, 0.05), 0.0, 0.85))])


if __name__ == "__main__":
    genera(ID, crea)
