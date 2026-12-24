"""Tubo rigido di ferro dal manicotto inferiore al basamento, con guarnizione e staffa. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from raffreddamento import AV, FERRO, FINE_TUBO, GOMITO, GOMMA, IND, INNESTO, Point, RAGGIO_TUBO, RUGGINE, VERSO_TUBO, VITE_TUBO, asta, box, condotto, finito, fondi, genera, giro, lunghezza, meno, piastra, quote, tubo_rigido, unary_union, BORDINO, DX, SU  # noqa: E402

ID = "tubo_acqua"


def crea(variante="nuovo"):
    q = quote(ID)
    r, s, ri = q["diametro"] / 2, q["spessore"], q["diametro_innesto"] / 2
    l = tubo_rigido()
    n = lunghezza(l)
    # Un pezzo solo: innesto piu' stretto con la gola della guarnizione, tubo, bordino per il manicotto.
    st = [(0, ri - s, ri - 0.4), (0.6, ri - s, ri), (3.5, ri - s, ri), (3.51, ri - s - 0.8, ri - 1.4), (6.5, ri - s - 0.8, ri - 1.4), (6.51, ri - s, ri), (14.2, ri - s, ri), (17.5, r - s, r)]
    st += [(17.5 + (n - 26.5) * k / 60, r - s, r) for k in range(1, 61)]
    st += [(n - 8, r - s, r), (n - 7, r - s + 0.6, r + BORDINO), (n - 4.5, r - s + 0.6, r + BORDINO), (n - 3, r - s, r), (n, r - s, r - 0.6)]
    o = condotto(l, sorted(st), 40)
    # Staffa saldata: abbraccia il tubo e va alla vite, appoggiata alla borchia.
    z = INNESTO.z - 2.02
    c = (INNESTO.y - VITE_TUBO.y, 0)
    sagoma = unary_union([Point(c).buffer(r + 3.5, 32), Point(0, 0).buffer(9, 24)]).convex_hull.difference(Point(c).buffer(r - 0.6, 48))
    esterno = piastra(list(sagoma.exterior.coords)[:-1], (VITE_TUBO.x, VITE_TUBO.y, z + 0.01), DX, SU, 1.99, 0.2)
    for buco in sagoma.interiors:
        meno(esterno, [piastra(list(buco.coords)[:-1], (VITE_TUBO.x, VITE_TUBO.y, z - 2), DX, SU, 7, 0)])
    meno(esterno, [asta(VITE_TUBO + AV * 8, VITE_TUBO + IND * 8, 3.3, 32, 0.1)])
    fondi(o, esterno)
    # Stacco per il ritorno del riscaldamento. Posizione ipotizzata, in comune con aria.py: importata qui per non creare un giro.
    from aria import D_TUBO, RITORNO, RITORNO_LUNGO, RITORNO_VERSO
    from auto import bocchettone
    fondi(o, asta(RITORNO - RITORNO_VERSO * 1.5, RITORNO + RITORNO_VERSO * 3.0, D_TUBO / 2 + 2.0, 40, 0.4))
    fondi(o, giro(bocchettone(D_TUBO, RITORNO_LUNGO), RITORNO, RITORNO_VERSO, 40))
    meno(o, [asta(RITORNO - RITORNO_VERSO * 4.0, RITORNO + RITORNO_VERSO * (RITORNO_LUNGO + 4), D_TUBO / 2 - 1.5, 40, 0.1)])
    anello = giro([(ri - 1.35, 8.6), (ri + 0.25, 8.6), (ri + 0.25, 10.4), (ri - 1.35, 10.4)], INNESTO + IND * 14.0 + AV * 14.0, IND, 48)
    vecchio = variante != "nuovo"
    return finito(ID, [(o, "ferro", RUGGINE if vecchio else FERRO), (anello, "guarnizione", GOMMA)])


if __name__ == "__main__":
    genera(ID, crea)
