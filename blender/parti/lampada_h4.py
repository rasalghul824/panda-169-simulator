"""Lampada H4 nel faro destro: due filamenti, tre lame. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import F11, OTTONE, ZINCO, finito, fondi, genera, giro, quote, trasparente, unisci  # noqa: E402

ID = "lampada_h4"


def crea(variante="nuova"):
    q, t = quote(ID), F11                 # w = avanti
    n, rf = q["lunghezza"], q["diametro_flangia"] / 2
    z = -60.0                             # flangia contro il riflettore
    base = t.cil((0, 0, z - 9), (0, 0, z + 1), 14, 40, 0.8)
    fondi(base, t.cil((0, 0, z - 1.6), (0, 0, z), rf, 48, 0.3))
    lame = [t.box(-4, 4, 7, 7.8, z - 12.1, z - 9.02, 0.1), t.box(-8.4, -7.6, -5, 3, z - 12.1, z - 9.02, 0.1), t.box(7.6, 8.4, -5, 3, z - 12.1, z - 9.02, 0.1)]
    vetro = giro([(0, 1.05), (9, 1.05), (9, 44), (7, 50), (0, 52)], t.p(0, 0, z), t.w, 40)
    bruciata = variante != "nuova"
    voci = [(base, "base", ZINCO), (unisci(lame, "lame"), "lame", OTTONE), (vetro, "vetro", trasparente("vetro", (0.9, 0.92, 0.95) if not bruciata else (0.05, 0.04, 0.04), 0.35 if not bruciata else 0.9))]
    assert n > 60
    return finito(ID, voci)


if __name__ == "__main__":
    genera(ID, crea)
