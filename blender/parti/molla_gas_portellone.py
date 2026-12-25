"""Molla a gas destra, a portellone chiuso: cilindro agganciato in alto al portellone, stelo in basso alla fiancata. In sede; la sinistra la specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from portellone_comune import ATTACCO_P, ATTACCO_S, TESTINA, base_molla  # noqa: E402
from porte import finito, fondi, genera, meno, quote  # noqa: E402
from auto import asta, giro  # noqa: E402

ID = "molla_gas_portellone"


def testina(p, asse, fuori, r):
    """Coppetta a sfera: `asse` verso il corpo della molla, `fuori` verso il perno."""
    o = giro([(0, -8.0), (4.0, -8.0), (8.0, -4.0), (8.0, 4.0), (6.5, TESTINA - 1.0), (r, TESTINA + 0.3), (0, TESTINA + 0.3)], p, asse, 40)
    return o, [giro([(0, -5.25), (2.6, -4.55), (4.55, -2.6), (5.25, 0), (4.55, 2.6), (2.6, 4.55), (0, 5.25)], p, asse, 36), asta(p, p + fuori * 20, 5.15, 36, 0)]


def crea(variante="nuova"):
    q = quote(ID)
    x, _, z = base_molla(ATTACCO_P, ATTACCO_S)
    n, r, rs = q["lunghezza_cilindro"], q["diametro_cilindro"] / 2, q["diametro_stelo"] / 2
    c, vuoti = testina(ATTACCO_P, -z, -x, 5.0)
    fondi(c, giro([(0, TESTINA), (r - 1.5, TESTINA), (r, TESTINA + 2), (r, TESTINA + n - 2), (r - 1.5, TESTINA + n), (0, TESTINA + n)], ATTACCO_P, -z, 48))
    vuoti += [giro([(0, TESTINA + 3), (r - 1.4, TESTINA + 3), (r - 1.4, TESTINA + n - 3), (0, TESTINA + n - 3)], ATTACCO_P, -z, 48), asta(ATTACCO_P - z * (TESTINA + n - 12), ATTACCO_P - z * (TESTINA + n + 12), rs + 0.15, 40, 0)]
    meno(c, vuoti)
    # Lo stelo e' lungo quanto basta perche' a molla estesa lo stantuffo si fermi contro il fondo.
    lungo = q["lunghezza"] - n - 2 * TESTINA + 3.2
    s, vuoti = testina(ATTACCO_S, z, x, rs)
    fondi(s, asta(ATTACCO_S + z * TESTINA, ATTACCO_S + z * (TESTINA + lungo + 1), rs, 40, 0.3))
    fondi(s, asta(ATTACCO_S + z * (TESTINA + lungo), ATTACCO_S + z * (TESTINA + lungo + 6), r - 1.6, 40, 0.5))
    meno(s, vuoti)
    buona = variante == "nuova"
    return finito(ID, [(c, "cilindro", ((0.03, 0.03, 0.032), 0.2, 0.45)), (s, "stelo", ((0.78, 0.78, 0.80), 1.0, 0.12) if buona else ((0.30, 0.19, 0.08), 0.5, 0.35))])

if __name__ == "__main__":
    genera(ID, crea)
