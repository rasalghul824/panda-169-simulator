"""Tubo rigido di ferro: innesto con guarnizione nella sede della pompa, ramo grosso per il radiatore, ramo sottile dietro lo scarico per il riscaldamento, una staffa. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from raffreddamento import AV, BORDINO, D_RITORNO, DRITTO, DX, FERRO, FINE_TUBO, GOMMA, IND, INNESTO, Point, RITORNO, RITORNO_LUNGO, RUGGINE, SU, SX, VERSO_TUBO, VITE_TUBO, asta, blocco, bocchettone, box, finito, fondi, genera, giro, meno, piastra, quote, ramo_grosso, ramo_sottile, tubo, unary_union  # noqa: E402

ID = "tubo_acqua"


def crea(variante="nuovo"):
    q = quote(ID)
    r, s, ri, rr = q["diametro"] / 2, q["spessore"], q["diametro_innesto"] / 2, D_RITORNO / 2
    dentro = INNESTO + DX * 14.0            # bocca dell'innesto, nella sede della pompa
    n = 14.0 + DRITTO
    # Fuori: innesto con la gola della guarnizione, tratto dritto, riduzione. Poi i due rami.
    o = giro([(0, 0), (ri - 0.4, 0), (ri, 0.6), (ri, 3.5), (ri - 1.4, 3.51), (ri - 1.4, 6.5), (ri, 6.51), (ri, 14.2), (r, 17.5), (r, n - 14), (rr + 0.05, n + 2), (0, n + 2)], dentro, SX, 48)
    fondi(o, tubo(ramo_sottile(), rr, 40))
    fondi(o, giro(bocchettone(D_RITORNO, RITORNO_LUNGO), RITORNO + DX * 0.7, SX, 40))
    fondi(o, tubo(ramo_grosso(), r, 48))
    fondi(o, giro([(0, -1), (r + 0.03, -1), (r + 0.03, 0), (r + BORDINO, 1), (r + BORDINO, 3.5), (r + 0.03, 5), (r - 0.6, 8.02), (0, 8.02)], FINE_TUBO - VERSO_TUBO * 8.0, VERSO_TUBO, 48))
    # Staffa saldata: linguetta sulla borchia del basamento, piegata in avanti fino al ramo sottile.
    c = RITORNO.x - VITE_TUBO.x
    sagoma = unary_union([box(-9, -c - 1, 9, -c + 1), Point(0, 0).buffer(9, 24)]).convex_hull
    staffa = piastra(list(sagoma.exterior.coords)[:-1], VITE_TUBO + IND * 0.03, DX, SU, 1.99, 0.2)
    z0, z1 = RITORNO.z + rr - 0.5, VITE_TUBO.z + 1.5
    fondi(staffa, blocco((RITORNO.x, VITE_TUBO.y, (z0 + z1) / 2), (0.9, 8.7, (z1 - z0) / 2), 0.1))
    meno(staffa, [asta(VITE_TUBO + AV * 8, VITE_TUBO + IND * 8, 3.3, 32, 0.1)])
    fondi(o, staffa)
    # Dentro.
    l, g = ramo_sottile(), ramo_grosso()
    vuoti = [giro([(0, -2), (ri - s, -2), (ri - s, 2.4), (ri - 1.4 - s, 2.8), (ri - 1.4 - s, 7.2), (ri - s, 7.6), (ri - s, 14.4), (r - s, 17.7), (r - s, n - 14.3), (rr - s + 0.05, n + 1.7), (0, n + 1.7)], dentro, SX, 48)]
    vuoti += [tubo([*l, RITORNO + SX * (RITORNO_LUNGO + 4.0)], rr - s, 40), tubo([*g, FINE_TUBO + VERSO_TUBO * 4.0], r - s, 48)]
    meno(o, vuoti)
    anello = giro([(ri - 1.35, 4.1), (ri + 0.25, 4.1), (ri + 0.25, 5.9), (ri - 1.35, 5.9)], dentro, SX, 48)
    vecchio = variante != "nuovo"
    return finito(ID, [(o, "ferro", RUGGINE if vecchio else FERRO), (anello, "guarnizione", GOMMA)])


if __name__ == "__main__":
    genera(ID, crea)
