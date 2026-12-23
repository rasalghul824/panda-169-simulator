"""Bobina doppia con quattro cavi e cappucci. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, AV, CANDELA_VERSO, P, PLASTICA, SOTTO_TESTA, blocco, candela, cil, fondi, giro, pezzo, scatola, sottrai, tubo_cavo, unisci  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "bobina_accensione"


def crea(variante="nuova"):
    q = quote(ID)
    S, rc, y0 = SOTTO_TESTA, q["diametro_cavo"] / 2, -190.0
    corpo = scatola(S + 74, S + 118, -208, -175.1, -50, q["larghezza"] - 50 - 30, 3)
    fondi(corpo, scatola(S + 86, S + 106, -214, -200, 8, 24, 2))
    cavi = []
    for i in range(4):
        livello = S + 82 + 9.5 * (3 - i)
        fondi(corpo, cil(P(livello, y0 + (6 if i % 2 else -6), -40), AV, 0, 22, 5.5, 24, 0.8))
        t, y = candela(i), candela(i).y
        t = t + CANDELA_VERSO * 19
        fine = t + CANDELA_VERSO * 70
        partenza = P(livello, y0 + (6 if i % 2 else -6), -56)
        cavo = tubo_cavo([partenza, P(livello, partenza.y, -88 - 4 * (i % 2)), P(livello, y, -88 - 4 * (i % 2)), fine + CANDELA_VERSO * 14, fine - CANDELA_VERSO * 6], rc)
        sottrai(cavo, cil(P(livello, partenza.y, -30), AV, 0, 32.05, 5.55, 24, 0.1))
        cappuccio = giro([(0, 57), (0, 78), (5, 78), (7.6, 74), (8.2, 60), (8.2, 38), (5.05, 38), (5.05, 57)], t, CANDELA_VERSO, 32)
        fondi(cavo, cappuccio)
        cavi.append(cavo)
    if variante != "nuova":
        sottrai(cavi[0], blocco(P(S + 82 + 9.5 * 3 + 5.2, -60, -88), (3.4, 1.0, 6), 0))
    staffa = scatola(S + 70, S + 73.9, -206, -175.1, -46, 26, 0.5)
    voci = [(corpo, "corpo", PLASTICA), (unisci(cavi, "cavi"), "cavi", ((0.05, 0.05, 0.055), 0.0, 0.6) if variante == "nuova" else ((0.11, 0.095, 0.08), 0.0, 0.9)), (staffa, "staffa", ACCIAIO_SCURO)]
    return pezzo(ID, voci)


if __name__ == "__main__":
    genera(ID, crea)
