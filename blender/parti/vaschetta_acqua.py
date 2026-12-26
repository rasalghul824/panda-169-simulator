"""Vaschetta di espansione: cilindro di plastica a due diametri attaccato al fianco destro del radiatore, collo filettato inclinato, liquido dentro. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from raffreddamento import A, COLLO, DX, FIANCO, FONDO_LIQUIDO, GIU, LIVELLI, PRESA_SFIATO, PRESA_VASCHETTA, R_BORDO, R_PERNO, R_SOTTO, R_SPINA, R_V, SU, SU_FONDO, SU_SPALLA, SU_TETTO, SX, VASCHETTA, VERSO_COLLO, asta, blocco, filetto, finito, fondi, genera, giro, meno, morbida, quote, tubo  # noqa: E402

ID = "vaschetta_acqua"
BASE = A(SU_FONDO, VASCHETTA.y, VASCHETTA.z)


def crea(variante="nuova"):
    q = quote(ID)
    s, rc, lungo = q["spessore"], q["diametro_collo"] / 2, q["lunghezza_collo"]
    h, hs = SU_TETTO - SU_FONDO, SU_SPALLA - SU_FONDO
    fuori = [(0, 0), (R_SOTTO - 3, 0), (R_SOTTO, 3), (R_SOTTO, hs - 5), (R_V, hs + 3), (R_V, h - 14), (R_BORDO, h - 11), (R_BORDO, h - 3), (R_BORDO - 5, h), (0, h)]
    corpo = giro(fuori, BASE, SU, 96)
    # Collo: tubo stretto, testa piu' larga col filetto in fase col tappo, contato dal bordo in giu'.
    f = filetto(rc - 0.35, q["passo_filetto"], -22, -3, -5.0)
    fondi(corpo, giro([(0, -lungo - 1), (15, -lungo - 1), (15, -34), (rc - 2.9, -27), (rc - 2.9, f[0][1] - 0.5), *f, (rc - 2.9, f[-1][1] + 0.4), (rc - 2.9, 0), (0, 0)], COLLO, VERSO_COLLO, 64))
    # Gomito in basso: finisce nel bicchiere del radiatore. In alto il perno a scatto.
    fine = PRESA_VASCHETTA + SX * 8
    gomito = morbida([BASE + SU * 1, A(-PRESA_VASCHETTA.x, VASCHETTA.y, VASCHETTA.z), A(-PRESA_VASCHETTA.x, FIANCO + 22, PRESA_VASCHETTA.z), fine], 15.0, 2.0)
    fondi(corpo, tubo(gomito, R_SPINA, 40))
    parete = A(-PRESA_SFIATO.x, VASCHETTA.y - 40, PRESA_SFIATO.z)
    perno = asta(parete, PRESA_SFIATO + SX * 11, R_PERNO, 40, 0.4)
    fondi(perno, giro([(0, 6.9), (R_PERNO, 6.9), (R_PERNO + 0.9, 7.2), (R_PERNO + 0.9, 7.9), (R_PERNO, 8.8), (0, 8.8)], PRESA_SFIATO, SX, 40))
    fondi(corpo, perno)
    for su in LIVELLI.values():     # MIN e MAX: due anelli in rilievo
        fondi(corpo, giro([(R_V - 1, -0.6), (R_V + 0.6, -0.6), (R_V + 0.6, 0.6), (R_V - 1, 0.6)], A(su, VASCHETTA.y, VASCHETTA.z), SU, 96))
    dentro = [(0, s), (R_SOTTO - 3 - s / 2, s), (R_SOTTO - s, 3 + s / 2), (R_SOTTO - s, hs - 4), (R_V - s, hs + 4), (R_V - s, h - s), (0, h - s)]
    vuoti = [giro(dentro, BASE, SU, 96), asta(COLLO - VERSO_COLLO * (lungo + 6), COLLO - VERSO_COLLO * 26, 12.5, 48, 0.1), asta(COLLO - VERSO_COLLO * 30, COLLO + VERSO_COLLO * 6, rc - 5.2, 48, 0.1)]
    vuoti += [tubo([BASE + SU * 5] + gomito + [fine + SX * 5], R_SPINA - s, 40), asta(parete + DX * 1, PRESA_SFIATO + SX * 14, 2.5, 32, 0.1)]
    crepata = variante != "nuova"
    if crepata:
        vuoti += [blocco((-SU_SPALLA - 24 - 6 * k, VASCHETTA.y - 8 + 5 * k, VASCHETTA.z - R_V), (3.6, 0.35, 0.9), 0) for k in range(4)]
    meno(corpo, vuoti)
    colore = ((0.80, 0.81, 0.78), 0.0, 0.45) if not crepata else ((0.62, 0.50, 0.27), 0.0, 0.6)
    # Liquido a freddo, a meta' tra MIN e MAX (basso, se la vaschetta perde). Il gioco muove solo quello sopra la spalla, dove l'area e' costante.
    livello = (LIVELLI["min"] - 6 if crepata else (LIVELLI["min"] + LIVELLI["max"]) / 2) - SU_FONDO
    k, g = FONDO_LIQUIDO - SU_FONDO, 0.3
    sotto = giro([(0, s + 0.05), (R_SOTTO - 3 - s / 2 - g, s + 0.05), (R_SOTTO - s - g, 3 + s / 2), (R_SOTTO - s - g, hs - 4 + g), (R_V - s - g, hs + 4 + g), (R_V - s - g, k - 0.02), (0, k - 0.02)], BASE, SU, 96)
    sopra = giro([(0, k), (R_V - s - g, k), (R_V - s - g, livello), (0, livello)], BASE, SU, 96)
    rosso = ((0.75, 0.08, 0.16), 0.0, 0.15)
    return finito(ID, [(corpo, "plastica", colore), (sopra, "liquido", rosso), (sotto, "liquido_sotto", rosso)])


if __name__ == "__main__":
    genera(ID, crea)
