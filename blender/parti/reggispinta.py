"""Cuscinetto reggispinta: scorre sulla guida della campana e preme le punte del diaframma. In sede, pedale su. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import G, L, LAVORATO, NERO, ORECCHIE, PRIMARIO, PUNTE, box, fondi, genera, pezzo, quote  # noqa: E402

ID = "reggispinta"


def orecchia(v, m):
    a, c = sorted((v * 21.5, v * m))
    return box(a, -7, c, 7)


def crea(variante="nuovo"):
    q = quote(ID)
    rg, rc, m = q["diametro_guida"] / 2, q["diametro_contatto"] / 2, q["larghezza"] / 2
    fine = PUNTE + q["altezza"]
    gira = G(PRIMARIO, [(14.7, PUNTE + 1), (rc - 1, PUNTE + 0.05), (rc + 1, PUNTE + 0.05), (20.5, PUNTE + 1.5), (20.5, 239.8), (14.7, 239.8)], 72)
    guida = G(PRIMARIO, [(rg, 236), (14.4, 236), (14.4, 240.1), (23, 240.1), (23, ORECCHIE - 0.4), (14.4, ORECCHIE - 0.4), (14.4, fine), (rg, fine)], 72)
    for v in (-1, 1):
        fondi(guida, L(orecchia(v, m), 238.2, ORECCHIE, 0.3))
    return pezzo(ID, [(gira, "anello", LAVORATO if variante == "nuovo" else ((0.35, 0.22, 0.13), 0.9, 0.55)), (guida, "guida", NERO)])


if __name__ == "__main__":
    genera(ID, crea)
