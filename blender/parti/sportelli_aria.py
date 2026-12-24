"""I tre sportelli dell'aria: parabrezza o bocchette, piedi, ricircolo. In sede, disegnati a riposo."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import A, BOCCA_ALTA, BOCCA_CENTRO, BOCCA_PIEDI, CASSA, CHIOCCIOLA, FUORI, PERNO_ALTO, PERNO_PIEDI, PERNO_R, PLASTICA_SPORTELLO, Y_LEVE, asta, finito, fondi, genera, quote, scatola  # noqa: E402

ID = "sportelli_aria"


def crea(variante="buoni"):
    s = quote(ID)["spessore"]
    y0, y1 = CASSA[2], CASSA[3]
    leva = lambda su, z, y: scatola(su - 22, su + 4, y, y + 2.4, z - 4, z + 4, 0.4)  # noqa: E731
    # Alto: sdraiato chiude la finestra del parabrezza; girato di 90 gradi chiude le bocchette.
    su, z = PERNO_ALTO
    alto = asta(A(su, Y_LEVE[0] + 0.3, z), A(su, y1 - 1.8, z), 3.0, 32, 0.3)
    fondi(alto, scatola(su + 1.2, su + 1.2 + s, BOCCA_CENTRO[0] - 3, BOCCA_CENTRO[1] + 3, BOCCA_ALTA[2] - 4, z, 0.2))
    fondi(alto, leva(su, z, Y_LEVE[0]))
    # Piedi: appeso, chiude la finestra bassa.
    su, z = PERNO_PIEDI
    piedi = asta(A(su, Y_LEVE[0] + 0.3, z), A(su, y1 - 1.8, z), 3.0, 32, 0.3)
    fondi(piedi, scatola(BOCCA_PIEDI[2] - 4, su, BOCCA_PIEDI[0] - 4, BOCCA_PIEDI[1] + 4, z + 1.2, z + 1.2 + s, 0.2))
    fondi(piedi, leva(su, z, Y_LEVE[0]))
    # Ricircolo: appeso chiude la finestra verso fuori; girato, quella verso l'abitacolo.
    su, z = PERNO_R
    ric = asta(A(su, y1 - 0.8, z), A(su, CHIOCCIOLA[1] + 5.5, z), 3.0, 32, 0.3)
    fondi(ric, scatola(FUORI[2] - 4, su, FUORI[0] - 3, FUORI[1] + 3, z - 2.0, z - 2.0 + s, 0.2))
    fondi(ric, scatola(su - 4, su + 24, CHIOCCIOLA[1] + 3.2, CHIOCCIOLA[1] + 5.6, z - 4, z + 4, 0.4))
    return finito(ID, [(alto, "alto", PLASTICA_SPORTELLO), (piedi, "piedi", PLASTICA_SPORTELLO), (ric, "ricircolo", PLASTICA_SPORTELLO)])


if __name__ == "__main__":
    genera(ID, crea)
