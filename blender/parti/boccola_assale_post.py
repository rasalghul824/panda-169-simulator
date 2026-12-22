"""Boccola elastica dell'assale. Asse Z, z=0 = centro."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, estruso, materiale, rifinisci, sottrai, tornito, unisci, vesti  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "boccola_assale_post"


def crea(variante="nuova"):
    q = quote(ID)
    ri, rc, re, rf = q["diametro_interno"] / 2, q["diametro_canotto"] / 2, q["diametro_esterno"] / 2 - 0.05, q["diametro_collare"] / 2
    m, a = q["lunghezza"] / 2, q["lunghezza_anello"] / 2
    canotto = tornito("canotto", [(ri, -m), (rc - 0.5, -m), (rc, -m + 0.5), (rc, m - 0.5), (rc - 0.5, m), (ri, m)], 64)
    anello = tornito("anello", [(re - 2, -a), (re - 0.6, -a), (re, -a + 0.6), (re, a + 0.05), (rf, a + 0.05), (rf, a + 2), (re - 2, a + 2)], 96)
    gomma = tornito("gomma", [(rc + 0.03, -a + 1), (rc + 5, -a + 3), (re - 6, -a + 3), (re - 2.03, -a + 0.5), (re - 2.03, a + 1.5), (re - 6, a - 2), (rc + 5, a - 2), (rc + 0.03, a)], 96)
    vecchia = variante == "strappata"
    if vecchia:  # gomma staccata su un arco, attorno al canotto
        sottrai(gomma, estruso("strappo", [(rc - 1, -9), (rc + 5, -13), (rc + 7, 0), (rc + 4, 12), (rc - 1, 8)], -60, 60))
    vesti(canotto, materiale("canotto", (0.6, 0.6, 0.61) if not vecchia else (0.3, 0.2, 0.14), 1.0 if not vecchia else 0.4, 0.35 if not vecchia else 0.8))
    vesti(anello, materiale("anello", (0.55, 0.55, 0.56) if not vecchia else (0.28, 0.19, 0.13), 1.0 if not vecchia else 0.4, 0.4 if not vecchia else 0.8))
    vesti(gomma, materiale("gomma", (0.025, 0.025, 0.027) if not vecchia else (0.08, 0.075, 0.07), 0, 0.7))
    pezzi = [canotto, anello, gomma]
    for o in pezzi:
        chiudi(o)
    ogg = unisci(pezzi, ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    genera(ID, crea)
