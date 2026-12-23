"""Spingidisco a diaframma: coperchio, piatto, diaframma con le linguette. In sede sul volano, pedale su. Il gioco flette il diaframma. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import ACCIAIO_SCURO, C, G, GHISA, LAMIERA, LAVORATO, P, PIATTO, PRIMARIO, QG, SX, VITI_SPINGIDISCO, fondi, genera, linea_diaframma, math, meno, passante, pezzo, sottrai, unisci  # noqa: E402

ID = "spingidisco"


def crea(variante="nuovo"):
    vecchio = variante != "nuovo"
    re, rf, rp, rc, sp = QG["diametro_esterno"] / 2, QG["raggio_fulcro"], QG["raggio_punte"], QG["raggio_piatto"], QG["spessore_diaframma"]
    d = linea_diaframma
    coperchio = G(PRIMARIO, [(97, 202.03), (re, 203.57), (98, 203.57), (97.2, 205), (97, 226.2), (95.5, 227.6), (70, 227.6), (70, 226.0), (94.5, 226.0), (95.4, 225.0)], 128)
    meno(coperchio, [passante(P(u, -203.6, z), SX, 3.2, -3, 5) for u, z in VITI_SPINGIDISCO])
    for k in range(6):   # finestre: fanno uscire calore e polvere
        a = math.radians(60 * k + 50)
        sottrai(coperchio, C((97 * math.cos(a), 97 * math.sin(a)), 207, 222, 14, 32, 0.1))
    anelli = [G(PRIMARIO, [(rf + 1.4 * math.cos(math.pi * j / 6), s + v * 1.4 * math.sin(math.pi * j / 6)) for j in range(12)], 96) for s, v in ((d(rf) - 1.45, 1), (d(rf) + sp + 1.45, 1))]
    piatto = G(PRIMARIO, [(64, PIATTO), (QG["diametro_piatto"] / 2, PIATTO), (QG["diametro_piatto"] / 2, 217), (rc + 3, 217.2), (rc + 0.8, d(rc) - 0.2), (rc - 0.8, d(rc) - 0.2), (rc - 3, 217.2), (64, 216)], 128)
    dia = G(PRIMARIO, [(14.6, d(14.6)), (rp, d(rp)), (rf, d(rf)), (90, d(90)), (90, d(90) + sp), (rf, d(rf) + sp), (rp, d(rp) + sp), (14.6, d(14.6) + sp)], 144)
    n = int(QG["linguette"])
    from disco_frizione import taglio
    for k in range(n):
        a = 360 / n * k
        sottrai(dia, taglio(a, 10, 58, 0.9, 205, 245))
        sottrai(dia, C((58 * math.cos(math.radians(a)), 58 * math.sin(math.radians(a))), 205, 245, 3.2, 20, 0.1))
    if vecchio:   # solco lasciato dal reggispinta
        sottrai(dia, G(PRIMARIO, [(rp - 1.9, d(rp) + sp - 0.9), (rp + 2.6, d(rp) + sp - 0.9), (rp + 2.6, 240), (rp - 1.9, 240)], 96))
    return pezzo(ID, [(coperchio, "coperchio", LAMIERA), (unisci(anelli, "a"), "fulcro", LAVORATO), (piatto, "piatto", GHISA if not vecchio else ((0.13, 0.14, 0.24), 0.9, 0.4)), (dia, "diaframma", ACCIAIO_SCURO if not vecchio else ((0.25, 0.17, 0.11), 0.9, 0.5))])


if __name__ == "__main__":
    genera(ID, crea)
