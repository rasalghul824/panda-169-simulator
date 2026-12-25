"""Interruttore dell'alzacristallo sulla plancia (H42 guida, H43 passeggero): bilanciere, corpo coi ganci, cornicetta. Origine sulla faccia della plancia, X di lato, Y in su, Z verso chi guida."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import GRIGIO, PLASTICA, Terna, V, finito, fondi, genera, meno, quote, tondo  # noqa: E402

ID = "interruttore_alzacristallo"


def crea(variante="buono"):
    q = quote(ID)
    t = Terna(V((0, 0, 0)), V((1, 0, 0)), V((0, 1, 0)))
    a, c = q["larghezza"] / 2, q["altezza"] / 2
    cornice = t.lastra(tondo(a + 3, c + 3, 4), 0.05, 3.0, 0.6)
    meno(cornice, [t.lastra(tondo(a - 2, c - 2, 2), -30, 30, 0)])
    corpo = t.lastra(tondo(a - 2.2, c - 2.2, 2), -11.0, 2.0, 0.6)
    fondi(corpo, t.lastra(tondo(5.1, 10.6, 1.2, 3), -17.2, -10.5, 0.3))
    # Bilanciere: due facce inclinate, con una freccia per lato.
    tasto = t.lastra(tondo(a - 3.5, c - 3.5, 2.5), 2.05, 7.0, 0.8)
    meno(tasto, [t.box(-30, 30, -1.5, 1.5, 5.6, 20, 0)])
    for d in (-1, 1):
        meno(tasto, [t.lastra([(-4, d * 6), (4, d * 6), (0, d * 11)] if d > 0 else [(-4, -6), (0, -11), (4, -6)], 6.4, 20, 0)])
    if variante != "buono":
        meno(tasto, [t.box(-30, 30, 4, 30, 2, 30, 0)])
    return finito(ID, [(corpo, "corpo", GRIGIO), (cornice, "cornice", PLASTICA), (tasto, "tasto", ((0.09, 0.09, 0.10), 0, 0.5))])


if __name__ == "__main__":
    genera(ID, crea)
