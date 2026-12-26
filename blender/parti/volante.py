"""Volante a tre razze col coperchio dell'airbag. Nasce in sede, a ruote dritte."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import ACCIAIO, NERO, PLASTICA, asta, b, finito, giro, meno, somma  # noqa: E402
from comune import estruso, posa  # noqa: E402
from minuteria import genera, quote  # noqa: E402
from piantone_sterzo import CIMA, LATO, SOPRA  # noqa: E402
from sterzo import PIANTONE, VOLANTE  # noqa: E402

ID = "volante"


def crea(variante="nuovo"):
    q = quote(ID)
    R, r = (q["diametro"] - q["diametro_corona"]) / 2, q["diametro_corona"] / 2
    ra = quote("piantone_sterzo")["diametro_albero"] / 2
    p = lambda ang, d, u: VOLANTE + (LATO * math.cos(ang) + SOPRA * math.sin(ang)) * d + PIANTONE * u  # noqa: E731
    corona = giro([(R + r * math.cos(t), r * math.sin(t)) for t in (2 * math.pi * i / 24 for i in range(24))], VOLANTE, PIANTONE, 96)
    mozzo = giro([(0, CIMA - 26), (20, CIMA - 26), (22, CIMA - 24), (22, CIMA + 2), (q["diametro_mozzo"] / 2 + 14, CIMA + 2), (q["diametro_mozzo"] / 2 + 14, CIMA + 8), (0, CIMA + 8)], VOLANTE, PIANTONE, 64)
    razze = [asta(p(a, 34, CIMA + 5), p(a, R - 4, -2), 6.5, 24, 1) for a in (0.12, math.pi - 0.12, -math.pi / 2 - 0.2, -math.pi / 2 + 0.2)]
    mozzo = somma([mozzo] + razze)
    meno(mozzo, [giro([(0, CIMA - 60), (ra + 0.05, CIMA - 60), (ra + 0.05, CIMA + 0.02), (0, CIMA + 0.02)], VOLANTE, PIANTONE), asta(VOLANTE + PIANTONE * (CIMA - 5), VOLANTE + PIANTONE * 30, 6.4, 32, 0.1)])
    meno(corona, [asta(p(a, 34, CIMA + 5), p(a, R - 3.9, -2), 6.6, 24, 0.1) for a in (0.12, math.pi - 0.12, -math.pi / 2 - 0.2, -math.pi / 2 + 0.2)])
    # Coperchio con l'airbag dentro: guscio cavo che copre mozzo e vite.
    fuori = giro([(0, -28), (74, -28), (78, -22), (76, -4), (60, 6), (0, 9)], VOLANTE, PIANTONE, 64)
    meno(fuori, [giro([(0, -40), (70, -40), (70, -10), (57, -0.5), (0, 3)], VOLANTE, PIANTONE, 64)] + [asta(p(a, 34, CIMA + 5), p(a, R - 3.9, -2), 8, 24, 0.1) for a in (0.12, math.pi - 0.12, -math.pi / 2 - 0.2, -math.pi / 2 + 0.2)])
    return finito(ID, [(corona, "corona", ((0.03, 0.03, 0.032), 0, 0.65)), (mozzo, "razze", ((0.12, 0.12, 0.125), 0.6, 0.5)), (fuori, "coperchio", ((0.05, 0.05, 0.053), 0, 0.55))])


if __name__ == "__main__":
    genera(ID, crea)
