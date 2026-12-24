"""Pompa e indicatore della benzina (N40): flangia, pompa immersa, galleggiante. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import ACCIAIO, N40, PLASTICA, finito, fondi, genera, giro, presa, quote, sottrai, tubo  # noqa: E402

ID = "pompa_carburante"


def crea(variante="nuovo"):
    q, t = quote(ID), N40                 # w = su
    r, h = q["diametro_flangia"] / 2, q["altezza"]
    flangia = giro([(0, 0), (r, 0), (r, 4), (r - 8, 7), (0, 7)], t.o, t.w, 64)
    fondi(flangia, presa("N40", 14))
    fondi(flangia, tubo([t.p(22, 0, 4), t.p(22, 0, 16), t.p(28, 0, 20), t.p(48, 0, 20)], 4, 20))
    pompa = t.cil((0, 0, -h + 20), (0, 0, -0.05), 24, 48, 2)
    cestello = t.cil((0, 0, -h + 8), (0, 0, -h + 19.9), 36, 48, 1.5)
    braccio = tubo([t.p(0, 24.5, -70), t.p(0, 34, -70), t.p(40, 40, -110), t.p(62, 40, -120)], 1.2, 12)
    galleggiante = t.box(54, 78, 30, 52, -134, -116, 2)
    sottrai(galleggiante, tubo([t.p(40, 40, -110), t.p(62, 40, -120), t.p(63, 40, -120.4)], 1.25, 12))
    return finito(ID, [(flangia, "flangia", PLASTICA), (pompa, "pompa", ((0.45, 0.45, 0.46), 1, 0.35) if variante == "nuovo" else ((0.27, 0.15, 0.08), 0.5, 0.85)), (cestello, "cestello", ((0.75, 0.75, 0.72), 0, 0.5)),
                       (braccio, "braccio", ACCIAIO), (galleggiante, "galleggiante", ((0.06, 0.05, 0.04), 0, 0.8))])


if __name__ == "__main__":
    genera(ID, crea)
