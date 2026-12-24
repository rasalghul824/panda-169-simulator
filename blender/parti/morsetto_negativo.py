"""Morsetto negativo della batteria, stretto sul polo. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import AVANTI, DX, OSSIDO, OTTONE, POLO_N, SU, Terna, ZINCO, finito, fondi, genera, giro, quote, sottrai  # noqa: E402

ID = "morsetto_negativo"


def crea(variante="nuovo"):
    q = quote(ID)
    t = Terna(POLO_N, DX, AVANTI)       # w = su
    r, h = q["diametro_foro"] / 2, q["altezza"]
    corpo = t.cil((0, 0, 1.7), (0, 0, h), r + 5, 48, 0.8)
    fondi(corpo, t.box(-7.5, 7.5, -r - 16, 0, 1.7, h, 0.6))
    # Foro conico come il polo, con un velo di gioco.
    sottrai(corpo, giro([(0, 0), (r + 0.17, 0), (r + 0.12, 1.5), (r - 0.92, 18.5), (0, 18.5)], POLO_N, SU, 48))
    sottrai(corpo, t.box(-1.2, 1.2, -r - 20, 0, 0, 30, 0))
    sottrai(corpo, t.cil((-20, -r - 10, 9), (20, -r - 10, 9), q["filetto"] / 2 + 0.1, 24, 0))
    vite = t.cil((-13, -r - 10, 9), (12.4, -r - 10, 9), q["filetto"] / 2, 24, 0.3)
    for u0, u1 in ((7.6, 12), (-12.6, -7.6)):
        fondi(vite, giro([(0, u0), (q["chiave"] / 1.7321, u0), (q["chiave"] / 1.7321, u1), (0, u1)], t.p(0, -r - 10, 9), t.u, 6))
    voci = [(corpo, "ottone", OTTONE), (vite, "vite", ZINCO)]
    if variante != "nuovo":
        voci[0] = (corpo, "ottone", OSSIDO)
        voci.append((t.cil((-4.6, -r - 9, h + 0.05), (-4.6, -r - 9, h + 2.4), 3.2, 9, 0.6), "ossido", ((0.55, 0.78, 0.72), 0, 1)))
    return finito(ID, voci)


if __name__ == "__main__":
    genera(ID, crea)
