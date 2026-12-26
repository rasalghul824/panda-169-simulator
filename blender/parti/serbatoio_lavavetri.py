"""Serbatoio del lavavetri nel passaruota davanti a destra (disegno Fiat 2046907): corpo, piede per la pompa, collo, tappo e liquido. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import asta, finito, giro, meno  # noqa: E402
from cellula import scatola  # noqa: E402
from comune import fondi  # noqa: E402
from elettrico import N22, SU, V  # noqa: E402
from minuteria import genera, quote  # noqa: E402
from tergi import COLLO, SERBATOIO, SU_TAPPO, VITI_SERBATOIO, Y_LONGHERONE  # noqa: E402

ID = "serbatoio_lavavetri"


P = lambda su, y, z: V((-su, y, z))  # noqa: E731


def crea(variante="buono"):
    q = quote(ID)
    s, rc = q["spessore"], q["diametro_collo"] / 2
    a0, a1, y0, y1, z0, z1 = SERBATOIO
    yc, zc = COLLO
    # Il piede passa sotto la pompa, che ci si infila dall'alto col suo gommino.
    boc = N22.p(0, 0, 0)
    su_b = -boc.x - 30.0 - 0.05 - 5.0                    # faccia alta del piede: 5 mm dentro la bocca della pompa
    pf = (su_b - 24.0, su_b, boc.y - 15.0, boc.y + 13.0, boc.z - 14.0, z0 + 12.0)

    def pieno(g, k):
        o = scatola(a0 + g, a1 - g, y0 + g, y1 - g, z0 + g, z1 - g, k)
        fondi(o, scatola(a0 - 14.0 + g, a0 + 30.0, y1 - 50.0 + g, y1 - g - 1.3, z0 + g + 1.1, z1 - 24.0 - g, k))
        fondi(o, scatola(pf[0] + g, pf[1] - g, pf[2] + g, pf[3] - g, pf[4] + g, pf[5] + 8.0, min(k, 4.0)))
        return o
    corpo = pieno(0.0, 12.0)
    fondi(corpo, asta(P(a1 - 8.0, yc, zc), P(SU_TAPPO, yc, zc), rc, 48, 0))
    dentro = pieno(s, 10.0)
    fondi(dentro, asta(P(a1 - 12.0, yc, zc), P(SU_TAPPO + 9.0, yc, zc), rc - s, 48, 0))
    # Orecchie sul longherone.
    for k, v in enumerate(VITI_SERBATOIO):
        su, z = -v.x, v.z
        fondi(corpo, scatola(su - 11.0, su + 11.0, Y_LONGHERONE, Y_LONGHERONE + 3.0, z - 11.0, z + 11.0, 0.5))
        d = 1 if k else -1
        fondi(corpo, scatola(su - 2.0, su + 2.0, Y_LONGHERONE + 1.0, y0 + 6.0, *sorted((z - d * 10.4, z - d * 26.0)), 0))
    vuoti = [dentro, asta(P(su_b - 9.0, boc.y, boc.z), P(su_b + 9.0, boc.y, boc.z), 7.6, 40, 0)] + [asta(v - V((0, 9, 0)), v + V((0, 9, 0)), 3.3, 32, 0) for v in VITI_SERBATOIO]
    if variante != "buono":
        vuoti += [scatola(60.0 + 9 * k, 69.4 + 9 * k, -40.0 + 6 * (k % 2), -39.2 + 6 * (k % 2) + 5.6, z1 - 6.0, z1 + 6.0, 0) for k in range(4)]
    meno(corpo, vuoti)
    t = q["diametro_tappo"] / 2
    c = P(SU_TAPPO, yc, zc)
    tappo = giro([(rc - s - 0.5, 0.15), (rc - s - 0.5, -9.0), (rc - s - 2.0, -9.0), (rc - s - 2.0, 1.0), (0, 1.0), (0, 4.0), (t - 4.0, 4.0), (t, 1.5), (t, -8.0), (t - 1.8, -8.0), (t - 1.8, 0.15)], c, SU, 48)
    colore = ((0.80, 0.80, 0.76), 0.0, 0.5) if variante == "buono" else ((0.62, 0.55, 0.40), 0.0, 0.7)
    pezzi = [(corpo, "plastica", colore), (tappo, "tappo", ((0.02, 0.12, 0.42), 0.0, 0.5))]
    if variante == "buono":
        # Liquido fin quasi al collo: lo stesso vuoto, un filo piu' piccolo, tagliato in piano.
        liquido = pieno(s + 0.4, 9.6)
        meno(liquido, [scatola(a1 - s - 5.0, a1 + 40.0, y0 - 9, y1 + 9, z0 - 40, z1 + 9, 0), asta(P(su_b - 9.0, boc.y, boc.z), P(su_b + 9.0, boc.y, boc.z), 8.2, 40, 0)])
        pezzi.append((liquido, "liquido", ((0.10, 0.35, 0.75), 0.0, 0.1)))
    return finito(ID, pezzi)


if __name__ == "__main__":
    genera(ID, crea)
