"""Body computer (M1) sotto la plancia: fusibili verso chi guida, connettori verso la paratia. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import FACCIA_M1, FILE_PLANCIA, GRIGIO, M1, Terna, finito, fondi, genera, meno, presa, quote, sede_fusibile, somma, tondo, unisci  # noqa: E402

ID = "body_computer"


def crea(variante="nuovo"):
    q, t = quote(ID), M1
    a, k = q["larghezza"] / 2, q["altezza"] / 2
    cassa = t.lastra(tondo(a, k, 5), FACCIA_M1, 18, 1.0)
    vuoti = []
    for n in FILE_PLANCIA:
        p, (x, y, z) = sede_fusibile(n)
        vuoti += [Terna(p + x * d, x, z).box(-1.6, 1.6, -0.6, 0.6, -14, 14, 0) for d in (-4.05, 4.05)]
    meno(cassa, vuoti)
    fondi(cassa, somma([t.box(-a - 14, a + 14, 40, 56, 10, 14, 0.6)]))
    meno(cassa, [t.cil((d * (a + 7), 48, 0), (d * (a + 7), 48, 20), 3.4, 24, 0.1) for d in (-1, 1)])
    prese = unisci([presa(p, 8.1) for p in ("M1 A", "M1 M", "M1 C", "M1 F", "M1 G")], "prese")
    targhetta = t.box(-48, 48, 8, 34, FACCIA_M1 - 0.4, FACCIA_M1 - 0.02, 0.1)
    guasto = variante != "nuovo"
    return finito(ID, [(cassa, "cassa", ((0.16, 0.16, 0.17), 0, 0.6) if not guasto else ((0.14, 0.11, 0.08), 0, 0.9)), (prese, "prese", GRIGIO), (targhetta, "targhetta", ((0.8, 0.8, 0.78), 0, 0.7))])


if __name__ == "__main__":
    genera(ID, crea)
