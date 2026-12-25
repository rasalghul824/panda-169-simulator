"""Braccio del tergilunotto a riposo: attacco sul millerighe, braccio che si alza sulla cerniera, spazzola da 330 sagomata sul vetro. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from portellone_comune import CERNIERA_T, DX, FILETTO_T, MOZZO_T, SPAZZOLA, SU_T, nel_piano, quota_vetro  # noqa: E402
from porte import finito, fondi, genera, lin, meno, tra  # noqa: E402
from auto import asta, piastra  # noqa: E402

ID = "braccio_tergilunotto"
NERO = ((0.03, 0.03, 0.032), 0.2, 0.5)


def striscia(uu, v, mezza, basso, alto):
    """Barra lungo u: v(u) al centro, larga 2 * mezza, tra le altezze basso(u) e alto(u)."""
    return tra(*[[[nel_piano(u, v(u) + k, h(u)) for h in (basso, alto)] for u in uu] for k in (-mezza, mezza)])


def crea(variante="nuovo"):
    u0, u1, v = SPAZZOLA
    w0, w1 = MOZZO_T, FILETTO_T - 0.05
    attacco = asta(nel_piano(0, 0, w0), nel_piano(0, 0, w1), 11.0, 48, 0.8)
    fondi(attacco, piastra([(4.0, -7.0), (CERNIERA_T - 5.0, -7.0), (CERNIERA_T - 5.0, 7.0), (4.0, 7.0)], nel_piano(0, 0, w0 + 1.0), DX, SU_T, w1 - w0 - 2.0, 0.8))
    meno(attacco, [asta(nel_piano(0, 0, w0 - 9), nel_piano(0, 0, w1 + 9), 4.1, 48, 0)])
    g = lambda u: quota_vetro(u, v)  # noqa: E731
    um = (u0 + u1) / 2
    fine = g(um) + 12.5
    k = lambda u: max(0.0, min(1.0, (u - CERNIERA_T - 10.0) / (um - CERNIERA_T - 10.0)))  # noqa: E731
    dolce = lambda u: k(u) ** 2 * (3 - 2 * k(u))  # noqa: E731
    alto = lambda u: MOZZO_T + 8.0 + (fine - MOZZO_T - 8.0) * dolce(u)  # noqa: E731
    braccio = striscia(lin(CERNIERA_T - 3.0, um + 9.0, 26), lambda u: v * dolce(u), 4.5, lambda u: alto(u) - 2.0, lambda u: alto(u) + 2.5)
    fondi(braccio, striscia(lin(u0 + 3.0, u1 - 3.0, 28), lambda u: v, 3.6, lambda u: g(u) + 7.4, lambda u: g(u) + 11.5))
    filo = 0.35
    uu = lin(u0, u1, 34)
    gomma = striscia(uu, lambda u: v, 0.7, lambda u: g(u) + filo, lambda u: g(u) + 5.0)
    fondi(gomma, striscia(uu, lambda u: v, 3.0, lambda u: g(u) + 4.0, lambda u: g(u) + 7.35))
    if variante != "nuovo":                         # gomma tagliata in due punti
        meno(gomma, [striscia([u, u + 5.0], lambda x: v, 6.0, lambda x: g(x) - 3.0, lambda x: g(x) + 3.8) for u in (um - 60.0, um + 70.0)])
    return finito(ID, [(attacco, "attacco", NERO), (braccio, "braccio", NERO), (gomma, "gomma", ((0.02, 0.02, 0.022), 0.0, 0.9))])

if __name__ == "__main__":
    genera(ID, crea)
