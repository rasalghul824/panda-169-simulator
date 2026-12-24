"""Sonda lambda a valle del catalizzatore, col suo cavo di lunghezza vera e la spina. In sede: assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import GOMMA, LAVORATO, PLASTICA, SONDA_VALLE, SONDA_VALLE_VERSO, SPINA_VALLE, SPINA_VALLE_VERSO, _in_vite, pezzo, tubo  # noqa: E402
from elettrico import Terna, tondo  # noqa: E402
from minuteria import genera, quote  # noqa: E402
from sonda_lambda import corpo_e_punta  # noqa: E402

ID = "sonda_valle"
PRESA = 14.0                        # lunghezza della presa in fondo al cavo


def linea_cavo(q):
    """Curva dalla sonda alla presa, lunga quanto dice il catalogo."""
    v, d = SONDA_VALLE_VERSO, SPINA_VALLE_VERSO
    a, c = SONDA_VALLE + v * (q["lunghezza"] - 24), SPINA_VALLE - d * PRESA

    def curva(h):
        p = (a, a + v * h, c - d * h, c)
        return [p[0] * (1 - t) ** 3 + p[1] * 3 * t * (1 - t) ** 2 + p[2] * 3 * t * t * (1 - t) + p[3] * t ** 3 for t in (k / 60 for k in range(61))]
    lunga = lambda l: sum((y - x).length for x, y in zip(l, l[1:])) + PRESA  # noqa: E731
    lo, hi = 1.0, 400.0
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if lunga(curva(m)) < q["lunghezza_cavo"] else (lo, m)
    l = curva(m)
    assert abs(lunga(l) - q["lunghezza_cavo"]) < 0.5, lunga(l)
    return l


def crea(variante="nuova"):
    q = quote(ID)
    corpo, punta = (_in_vite(o, SONDA_VALLE, SONDA_VALLE_VERSO) for o in corpo_e_punta(q))
    l = linea_cavo(q)
    l[0] = l[0] + SONDA_VALLE_VERSO * 0.02
    t = Terna(SPINA_VALLE, (0, 1, 0), SPINA_VALLE_VERSO.cross(SONDA_VALLE_VERSO.__class__((0, 1, 0))))
    presa = t.lastra(tondo(10.6, 5.1, 1.2, 3), -PRESA + 0.05, 0, 0.4)
    sporca = variante != "nuova"
    return pezzo(ID, [(corpo, "acciaio", LAVORATO), (punta, "punta", ((0.75, 0.74, 0.70), 0.0, 0.95) if sporca else ((0.30, 0.27, 0.24), 0.6, 0.6)), (tubo(l, 2.8, 16), "cavo", GOMMA), (presa, "presa", PLASTICA)])


if __name__ == "__main__":
    genera(ID, crea)
