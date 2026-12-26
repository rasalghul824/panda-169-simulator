"""Cintura posteriore destra: arrotolatore dietro il finestrino, nastro che esce dalla fessura e scende fino all'attacco basso. In sede, riavvolta; la sinistra la specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import interseca  # noqa: E402
from interni import A, DX, Fianco, GUIDA, NASTRO, RIVESTIMENTO, box, finito, fondi, foro, genera, lin, meno, pelle, quote, scatola, tra  # noqa: E402
from rivestimenti import ARROTOLATORE, FACCIA_NASTRO, SOTTO_ARR, SOTTO_RIV, VITE_ARROTOLATORE, VITE_BASSA_P, Z_ARR, dentro  # noqa: E402

ID = "cintura_post"


def nastro(punti, largo, s):
    """Fettuccia tra punti (su, z, profondita'), larga lungo z."""
    f = lambda e: [[A(su, pelle(z, su) - p - e, z + v * largo / 2) for su, z, p in punti] for v in (-1, 0, 1)]  # noqa: E731
    return tra(f(0.0), f(s))


def crea(variante="buona"):
    q = quote(ID)
    w, s = q["larghezza_nastro"], q["spessore_nastro"]
    s0, s1 = ARROTOLATORE
    y1 = pelle(Z_ARR, s1) - 78.4                    # la lamiera qui e' inclinata: la cassa sta staccata in basso
    cassa = scatola(s0, s1, y1 - 40.0, y1, Z_ARR - 31.0, Z_ARR + 31.0, 3)
    sa = VITE_ARROTOLATORE[1]
    yv = dentro(*VITE_ARROTOLATORE, SOTTO_ARR).y
    ferri = scatola(sa - 13.0, s0 + 5.0, yv + 0.05, yv + 30.0, Z_ARR - 17.0, Z_ARR + 17.0, 0.5)
    interseca(ferri, Fianco.lastra(77.0, 130.0, box(Z_ARR - 40, sa - 40, Z_ARR + 40, s0 + 40)))
    fondi(ferri, scatola(s0 - 7.0, s0 + 6.0, y1 - 9.0, yv + 1.4, Z_ARR - 17.0, Z_ARR + 17.0, 0.5))     # gradino tra linguetta e cassa
    fondi(cassa, ferri)
    meno(cassa, [foro(dentro(*VITE_ARROTOLATORE, SOTTO_ARR), DX, 5.4, 14)])
    zb, sb = VITE_BASSA_P
    yb = dentro(zb, sb, SOTTO_RIV).y
    piede = scatola(sb - 11, sb + 26, yb + 0.05, yb + 3.4, zb - 16, zb + 16, 0.5)
    meno(piede, [foro(dentro(zb, sb, SOTTO_RIV), DX, 4.6, 9)])
    # Dalla cassa, sotto, il nastro va alla fessura; poi davanti ai rivestimenti fino all'attacco.
    pc = pelle(Z_ARR, s0) - (y1 - 32.0)
    su_f, su_b = 876.0, sb + 21.0
    p = [(s0 - 0.4, Z_ARR, pc), (s0 - 14.0, Z_ARR, pc + 1.0), (su_f + 4.0, Z_ARR, 127.0), (su_f, Z_ARR, 133.0), (su_f - 3.0, Z_ARR, 143.0), (su_f - 9.0, Z_ARR - 2.0, FACCIA_NASTRO)]
    p += [(su_f - 9.0 + (430.0 - su_f + 9.0) * t, Z_ARR - 2.0 + (zb + 34.0 - Z_ARR + 2.0) * t, FACCIA_NASTRO) for t in lin(0.0, 1.0, 28)[1:]]
    p += [(su_b + 14.0, zb + 6.0, 118.0), (su_b, zb, SOTTO_RIV + 0.2)]
    n = nastro(p, w, s)
    if variante != "buona":                         # tagliata sul bordo, dove striscia
        meno(n, [scatola(600.0 + 23 * k, 606.0 + 23 * k, -160.0, 120.0, zz + w / 2 - 6 - 2 * (k % 3), zz + w / 2 + 30, 0) for k in range(6) for zz in [zb + 34.0 + (Z_ARR - 2.0 - zb - 34.0) * (603.0 + 23 * k - 430.0) / (su_f - 439.0)]])
    return finito(ID, [(cassa, "arrotolatore", RIVESTIMENTO), (piede, "attacco", GUIDA), (n, "nastro", NASTRO)])


if __name__ == "__main__":
    genera(ID, crea)
