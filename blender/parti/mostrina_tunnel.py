"""Mostrina davanti al freno a mano: lastra a scatto sul mobiletto, col foro della presa P50. In sede. Forma dal disegno Fiat 7040L20, misure ipotizzate."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import P50, finito, fondi, genera, meno, quote, tondo  # noqa: E402
from interni import RIVESTIMENTO  # noqa: E402

ID = "mostrina_tunnel"


def crea(variante="buona"):
    q, t = quote(ID), P50                           # w = su, w = 0 faccia di sopra; v = avanti
    a, h, s = q["larghezza"] / 2, q["profondita"] / 2, q["spessore"]
    o = t.lastra(tondo(a, h, 9), -s, 0, 0.8)
    fondi(o, t.box(-a + 5.0, a - 5.0, -h + 1.0, -h + 3.2, -56.0, -s + 0.5, 0.4))         # parete che chiude il vano verso la vaschetta
    # Quattro linguette a scatto sui fianchi; il dente guarda in fuori.
    for u in (-1, 1):
        for k, v in enumerate((-18.0, 16.0)):
            if variante != "buona" and u > 0 and k == 0:
                continue
            c = u * (a - 4.6)
            fondi(o, t.box(c - 1.0, c + 1.0, v, v + 9.0, -16.0, -s + 0.5, 0.3))
            fondi(o, t.box(min(c, c + u * 2.0), max(c, c + u * 2.0), v + 0.5, v + 8.5, -15.0, -12.0, 0.4))
    meno(o, [t.cil((0, 0, -10.0), (0, 0, 10.0), q["diametro_foro"] / 2, 64, 0)])
    return finito(ID, [(o, "plastica", RIVESTIMENTO)])


if __name__ == "__main__":
    genera(ID, crea)
