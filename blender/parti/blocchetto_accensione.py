"""Blocchetto di accensione (H1) a lato del piantone, con la chiave. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import H1, NERO, PLASTICA, asta, finito, fondi, genera, presa, quote, sottrai, tubo  # noqa: E402

ID = "blocchetto_accensione"


def crea(variante="nuovo"):
    q, t = quote(ID), H1                  # u = piantone (verso chi guida), v = destra
    r = q["diametro"] / 2
    n = q["lunghezza"]
    corpo = asta(t.p(-14, 24, 0), t.p(-14, 70.0, 0), r, 48, 1)
    fondi(corpo, t.box(-14 - 16, 2, 24, 42, -14, 14, 1.5))
    # Il canotto della chiave guarda chi guida.
    fondi(corpo, asta(t.p(-20, 50, 0), t.p(n - 40, 50, 0), 15, 48, 1.5))
    sottrai(corpo, t.box(n - 60, n, 48.8, 51.2, -5, 5, 0))
    chiave = t.box(n - 58, n - 38.5, 49.2, 50.8, -4.4, 4.4, 0.1)
    fondi(chiave, t.box(n - 39, n - 8, 46.5, 53.5, -13, 13, 2.0))
    prese = presa("H1", 8.1)
    # Fascetta attorno al tubo del piantone.
    fascetta = asta(t.p(-26, 0, 0), t.p(-2, 0, 0), 28.5, 64, 0.8)
    sottrai(fascetta, asta(t.p(-40, 0, 0), t.p(10, 0, 0), 23.1, 64, 0))
    sottrai(fascetta, t.box(-40, 10, -17, 17, -45, -12, 0))      # qui passano i piedi della centralina del servosterzo
    sottrai(corpo, asta(t.p(-60, 0, 0), t.p(90, 0, 0), 28.4, 64, 0))
    fondi(corpo, fascetta)
    usato = variante != "nuovo"
    return finito(ID, [(corpo, "zama", ((0.5, 0.5, 0.51), 0.8, 0.45) if not usato else ((0.33, 0.31, 0.28), 0.6, 0.7)), (prese, "prese", PLASTICA), (chiave, "chiave", NERO)])


if __name__ == "__main__":
    genera(ID, crea)
