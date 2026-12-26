"""Forme comuni di bracci e spazzole davanti (blender/tergi.py)."""
import tergi as T
from auto import asta, finito, meno, piastra
from comune import fondi
from minuteria import quote
from superfici import lin, tra
from tergi import PERNI, PIANO as P

NERO = ((0.03, 0.03, 0.032), 0.2, 0.5)
ALTO_BRACCIO = 17.5                 # base del braccio sopra il filo della gomma, al centro della spazzola


def _assi(quale):
    pu, pv, pw = PERNI[quale]
    _, _, d = T.cerniera(quale)
    return (pu, pv, pw), d


def barra(quale, rr, mezza, w0, w1):
    """Striscia lungo il braccio: r dal perno, larga 2 * mezza(r), tra due altezze."""
    (pu, pv, _), d = _assi(quale)
    return tra(*[[[P.p(pu + d.x * r - d.y * k * mezza(r), pv + d.y * r + d.x * k * mezza(r), h(r)) for h in (w0, w1)] for r in rr] for k in (-1, 1)])


def braccio(id_, quale, fiacco):
    q = quote(id_)
    (pu, pv, pw), _ = _assi(quale)
    s, m = q["spessore"], q["larghezza"] / 2
    R, h = T.BRACCIO[quale], T.CERNIERA
    filo = T.filo_spazzola(quale)
    fine = filo[len(filo) // 2][2] + ALTO_BRACCIO + 2.2
    # Attacco: mozzo basso sull'albero, poi uno scalino per passare sopra il bordo del vetro.
    base = pw + 2.8
    gradino = lambda r: base + 7.0 * max(0.0, min(1.0, (r - 9.5) / 5.0))  # noqa: E731
    attacco = barra(quale, [4.0, 9.0, 11.0, 12.9, 14.5, 24.0, h - 3.0], lambda r: 5.6, lambda r: max(gradino(r) - 9.0, pw - 8.0) if r < 12.0 else gradino(r) - 4.6, lambda r: min(gradino(r), pw - 0.05) if r < 9.6 else gradino(r))
    mozzo = asta(P.p(pu, pv, pw - 8.6), P.p(pu, pv, pw - 0.05), 9.5, 44, 0)
    buco = lambda n: asta(P.p(pu, pv, pw - 30.0), P.p(pu, pv, pw + 9.0), 5.25, n, 0)  # noqa: E731
    meno(attacco, [buco(36)])
    meno(mozzo, [buco(36)])
    fondi(attacco, mozzo)
    k = lambda r: max(0.0, min(1.0, (r - h) / (R * 0.55 - h)))  # noqa: E731
    dolce = lambda r: k(r) ** 2 * (3 - 2 * k(r))  # noqa: E731
    sotto = lambda r: gradino(99.0) - 5.0 + (fine - gradino(99.0) + 5.0) * dolce(r)  # noqa: E731
    lungo = barra(quale, lin(h - 2.2, R + 11.0, 30), lambda r: m * (1.0 - 0.35 * k(r)), sotto, lambda r: sotto(r) + s)
    if fiacco:                      # molla scoperta e allentata: manca il coperchietto
        meno(lungo, [barra(quale, [h + 14.0, h + 60.0], lambda r: 3.0, lambda r: sotto(r) - 9.0, lambda r: sotto(r) + 20.0)])
    return finito(id_, [(attacco, "attacco", NERO), (lungo, "braccio", NERO)])


def spazzola(id_, quale, dura):
    filo = T.filo_spazzola(quale, 45)
    n = len(filo)

    def striscia(i0, i1, mezza, w0, w1, corto=0.0):
        pp = [list(p) for p in filo[i0:i1]]
        for i, j in ((0, 1), (-1, -2)):         # un poco piu' corta: mai due facce sullo stesso piano
            pp[i] = [a + (b - a) * corto for a, b in zip(pp[i], pp[j])]
        out = []
        for lato in (-1, 1):
            riga = []
            for i, (u, v, w) in enumerate(pp):
                a, b = filo[max(i0 + i - 1, 0)], filo[min(i0 + i + 1, n - 1)]
                du, dv = b[0] - a[0], b[1] - a[1]
                l = (du * du + dv * dv) ** 0.5
                riga.append([P.p(u - dv / l * mezza * lato, v + du / l * mezza * lato, w + h) for h in (w0, w1)])
            out.append(riga)
        return tra(*out)
    gomma = striscia(0, n, 0.7, 0.0, 5.0)
    fondi(gomma, striscia(0, n, 3.0, 4.2, 7.0, 0.1))
    if dura:                        # gomma tagliata in tre punti
        for i in (9, 24, 33):
            u, v, w = filo[i]
            meno(gomma, [asta(P.p(u, v - 6.0, w), P.p(u, v + 6.0, w), 3.2, 16, 0)])
    telaio = striscia(1, n - 1, 3.6, 7.05, 10.6)
    c = n // 2
    fondi(telaio, striscia(c - 3, c + 4, 4.4, 10.0, ALTO_BRACCIO - 0.1, 0.2))
    return finito(id_, [(telaio, "telaio", NERO), (gomma, "gomma", ((0.02, 0.02, 0.022), 0.0, 0.9))])
