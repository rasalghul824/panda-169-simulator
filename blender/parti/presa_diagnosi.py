"""Presa di diagnosi EOBD a 16 vie (R10), sotto la scatola fusibili della plancia. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import OTTONE, R10, ZINCO, finito, fondi, genera, meno, quote, somma, tondo, unisci  # noqa: E402,F401

ID = "presa_diagnosi"
VERDE = ((0.20, 0.42, 0.34), 0.0, 0.95)


def trapezio(sopra, sotto, alto):
    """La presa entra in un verso solo: il lato in alto e' piu' lungo."""
    return [(-sotto / 2, -alto / 2), (sotto / 2, -alto / 2), (sopra / 2, alto / 2), (-sopra / 2, alto / 2)]


def crea(variante="nuova"):
    q, t = quote(ID), R10
    a, h, fondo = q["larghezza"], q["altezza"], q["profondita"]
    corpo = t.lastra(trapezio(a, a - 7, h), -fondo / 2, fondo / 2, 0.8)
    meno(corpo, [t.lastra(trapezio(a - 4, a - 11, h - 4), -fondo / 2 - 5, fondo / 2 - 4, 0.0)])       # bocca verso chi guida
    lingua = t.box(-17.5, 17.5, -1.6, 1.6, -fondo / 2 + 4, fondo / 2 - 3, 0.2)      # isola con i contatti sopra e sotto
    fondi(corpo, lingua)
    fondi(corpo, somma([t.box(-a / 2 - 11, a / 2 + 11, h / 2 - 6, h / 2 - 3, fondo / 2 - 9, fondo / 2 - 1, 0.4)]))     # alette di fissaggio
    meno(corpo, [t.cil((s * (a / 2 + 6), h / 2 - 20, fondo / 2 - 5), (s * (a / 2 + 6), h / 2 + 5, fondo / 2 - 5), 1.7, 20, 0.0) for s in (-1, 1)])
    passo = q["passo_contatti"]
    # Otto contatti per fila, uno staccato dall'altro: 1-8 sopra, 9-16 sotto.
    lame = unisci([t.box(passo * (i - 3.5) - 0.7, passo * (i - 3.5) + 0.7, *((1.65, 2.4) if fila else (-2.4, -1.65)), -fondo / 2 + 6, fondo / 2 - 5, 0.1) for fila in (0, 1) for i in range(8)], "lame")
    vecchia = variante != "nuova"
    return finito(ID, [(corpo, "corpo", ((0.05, 0.05, 0.055), 0, 0.55)), (lame, "lame", VERDE if vecchia else OTTONE)])


if __name__ == "__main__":
    genera(ID, crea)
