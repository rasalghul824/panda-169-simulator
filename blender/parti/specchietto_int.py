"""Specchietto interno: piastrina incollata al parabrezza, attacco che ci scorre sopra, corpo e specchio. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import A, DX, GUIDA, IND, M, RIVESTIMENTO, SU, Vector, asta, finito, fondi, genera, meno, quote  # noqa: E402
from elettrico import Terna, tondo  # noqa: E402
from rivestimenti import N_VETRO, PIASTRINA  # noqa: E402

ID = "specchietto_int"


def crea(variante="buono"):
    q = quote(ID)
    su_vetro = DX.cross(N_VETRO) if DX.cross(N_VETRO).dot(SU) > 0 else N_VETRO.cross(DX)
    t = Terna(PIASTRINA, DX, su_vetro)
    if t.w.dot(N_VETRO) < 0:
        t = Terna(PIASTRINA, -DX, su_vetro)         # w = verso l'abitacolo
    # Coda di rondine: stretta contro il vetro, larga fuori, e piu' stretta in alto.
    cuneo = lambda a, giu, su: [(v * (12.0 - q / 16.0 + a), q) for v, q in ((-1, giu), (1, giu), (1, su), (-1, su))]  # noqa: E731
    piastrina = t.lastra(cuneo(-2.5, -16, 16), 0.0, 2.3, 0.1)
    fondi(piastrina, t.lastra(cuneo(0.0, -16, 16), 2.0, 4.0, 0.2))
    # Attacco: guscio aperto in basso, si infila dall'alto e si sfila in su.
    attacco = t.lastra(tondo(19.0, 23.0, 5.0), 0.3, 12.0, 0.8)
    meno(attacco, [t.lastra(cuneo(-2.1, -60, 16.5), -9.0, 1.9, 0), t.lastra(cuneo(0.4, -60, 16.5), 1.8, 4.4, 0)])
    centro = PIASTRINA + N_VETRO * 62.0 - SU * 34.0
    fondi(attacco, asta(t.p(0, -8, 9.0), centro - Vector((0, 0, 0)), 7.0, 32, 0.5))
    guarda = (IND - SU * 0.10).normalized()
    c = Terna(centro + guarda * 6.0, DX, SU)
    if c.w.dot(guarda) < 0:
        c = Terna(centro + guarda * 6.0, -DX, SU)
    a, h = q["larghezza"] / 2, q["altezza"] / 2
    corpo = c.lastra(tondo(a, h, 16.0, 7), 1.5, 26.0, 5.0)
    meno(corpo, [c.lastra(tondo(a - 4.0, h - 4.0, 13.0, 7), 22.0, 40.0, 0)])
    fondi(attacco, c.cil((0, 0, -7.0), (0, 0, 1.2), 10.0, 32, 0.6))
    specchio = c.lastra(tondo(a - 4.3, h - 4.3, 12.7, 7), 22.2, 25.0, 0.2)
    if variante != "buono":                         # argento mangiato in un angolo
        meno(specchio, [c.cil((a - 12.0 - 9 * k, -h + 8.0 + 3 * k, 24.4), (a - 12.0 - 9 * k, -h + 8.0 + 3 * k, 40.0), 9.0 - 1.7 * k, 20 + k, 0) for k in range(4)])
    return finito(ID, [(piastrina, "piastrina", GUIDA), (attacco, "attacco", RIVESTIMENTO), (corpo, "corpo", RIVESTIMENTO), (specchio, "specchio", ((0.80, 0.82, 0.84), 1.0, 0.04))])


if __name__ == "__main__":
    genera(ID, crea)
