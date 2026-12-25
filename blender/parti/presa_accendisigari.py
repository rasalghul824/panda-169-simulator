"""Presa accendisigari (P50): bicchiere di lamiera = massa, contatto in fondo = positivo, anello che si illumina con le posizioni, presa a tre vie sotto. In sede, in piedi nella mostrina."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import GRIGIO, OTTONE, P50, RAME, finito, fondi, genera, presa, quote, trasparente  # noqa: E402

ID = "presa_accendisigari"
CORPO, CUSTODIA = 15.0, 16.2                        # raggi


def crea(variante="buona"):
    q, t = quote(ID), P50                           # w = su
    r, n = q["diametro_interno"] / 2, q["profondita"]
    fuori = r + 0.8
    bicchiere = t.giro([(r, 1.5), (fuori, 1.5), (fuori, -n - 0.9), (5.0, -n - 0.9), (5.0, -n), (r, -n)], lati=64)
    corpo = t.giro([(fuori + 0.1, 0.0), (CORPO, 0.0), (CORPO, -q["altezza"]), (0, -q["altezza"]), (0, -n - 7.0), (3.0, -n - 7.0), (3.0, -n - 3.0), (4.2, -n - 1.0), (fuori + 0.1, -n - 1.0)], lati=64)
    fondi(corpo, presa("P50", 22.0))
    contatto = t.giro([(0, -n + 2.6), (3.0, -n + 2.6), (3.4, -n + 2.2), (3.4, -n + 0.6), (2.9, -n + 0.6), (2.9, -n - 6.8), (0, -n - 6.8)], lati=40)
    anello = t.giro([(fuori + 0.1, 0.1), (CORPO + 0.1, 0.1), (CORPO + 0.1, -20.0), (CUSTODIA, -20.0), (CUSTODIA, 0.1), (q["diametro_anello"] / 2 - 0.4, 0.1), (q["diametro_anello"] / 2, 0.5), (q["diametro_anello"] / 2, 1.5), (q["diametro_anello"] / 2 - 0.6, 2.5), (q["diametro_anello"] / 2 - 2.0, 3.0), (fuori + 0.1, 3.0)], lati=64)
    voci = [(corpo, "corpo", GRIGIO), (bicchiere, "bicchiere", ((0.55, 0.55, 0.54), 1.0, 0.35)), (contatto, "contatto", OTTONE), (anello, "anello", trasparente("anello", (0.95, 0.40, 0.05) if variante != "spenta" else (0.35, 0.16, 0.05), 0.75))]
    if variante == "in_corto":                      # una monetina in fondo unisce contatto e bicchiere
        voci.append((t.cil((r - 8.35, 0, -n + 2.7), (r - 8.35, 0, -n + 4.4), 8.1, 48, 0.2), "moneta", RAME))
    return finito(ID, voci)


if __name__ == "__main__":
    genera(ID, crea)
