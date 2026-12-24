"""Poggiatesta con le due aste. Origine in mezzo alle aste, sulla cima dello schienale; asse in alto."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import A, GUIDA, SU, TESSUTO, asta, finito, fondi, genera, quote, scatola  # noqa: E402
from comune import come_fusione, uv_cubica  # noqa: E402

ID = "poggiatesta"


def crea(variante="buono"):
    q = quote(ID)
    k, h, p, i = q["larghezza"] / 2, q["altezza"], q["profondita"] / 2, q["interasse_aste"] / 2
    o = scatola(34.0, 34.0 + h, -k, k, -p, p, 16)
    come_fusione(o, 6.0, 6, 5000)
    uv_cubica(o, 60)
    ferro = asta(A(2.0, -i, 0), A(28.0, -i, 0), 5.0, 32)
    fondi(ferro, asta(A(2.0, i, 0), A(28.0, i, 0), 5.0, 32))
    fondi(ferro, asta(A(25.0, -i - 4, 0), A(25.0, i + 4, 0), 4.5, 32))
    return finito(ID, [(o, "tessuto", TESSUTO), (ferro, "aste", ((0.45, 0.45, 0.46), 1.0, 0.35))], 60)


if __name__ == "__main__":
    genera(ID, crea)
