"""Serratura della porta davanti destra (N51), chiusa: scatola col motorino della chiusura centralizzata, forchetta che gira, asta della maniglia esterna, cavo della maniglia interna. In sede; dietro e' la stessa, spostata; la sinistra la specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import A, AV, FACCIA_SERRATURA, GIOCO, IND, PERNO_FORCHETTA, PLASTICA_NERA, QSP, R_FORCHETTA, SU_BARRA, VITI_SERRATURA, Y_BARRA, ZINCATO, asta, filettato, finito, fondi, genera, meno, scatola  # noqa: E402
from auto import morbida, tubo  # noqa: E402
from elettrico import tondo as rettangolo  # noqa: E402
from elettrico import SU as VERSO_SU, terna_porta  # noqa: E402

ID = "serratura_porta"
SPINA = A(360.0, 84.0, 1216.8)                      # faccia del connettore, guarda avanti


def crea(variante="buona"):
    q = QSP
    su, y = PERNO_FORCHETTA
    z1 = FACCIA_SERRATURA - 0.85                    # contro la lamiera, dall'interno
    corpo = scatola(325.0, 325.0 + q["altezza"], 63.5, 63.5 + q["spessore"], 1262.0, z1, 1.5)
    fondi(corpo, scatola(343.0, 420.0, 67.0, 101.0, 1225.0, 1264.0, 3.0))           # motorino
    fondi(corpo, terna_porta(SPINA, AV, VERSO_SU).lastra(rettangolo(10.6, 5.1, 1.2, 3), -9.0, 0, 0.3))
    # Bocca dello scontrino e posto della forchetta, col suo perno.
    meno(corpo, [scatola(SU_BARRA - 6.5, SU_BARRA + 6.5, 40.0, 95.0, FACCIA_SERRATURA - 28.5, z1 + 10, 0), asta(A(su, y, 1303.5), A(su, y, 1312.5), R_FORCHETTA + 1.5, 64, 0)])
    fondi(corpo, asta(A(su, y, 1302.0), A(su, y, 1314.0), 4.8, 32, 0.1))
    meno(corpo, [filettato(p, IND, "vite_serratura_porta") for p in VITI_SERRATURA])
    # Forchetta: la gola tiene la barra, il labbro verso l'abitacolo passa nella finestra dello scontrino.
    f = asta(A(su, y, 1305.0), A(su, y, 1311.0), R_FORCHETTA, 72, 0.4)
    meno(f, [asta(A(su, y, 1290.0), A(su, y, 1330.0), 5.0, 32, 0), scatola(SU_BARRA - 30.0, SU_BARRA + 3.6, y - 4.8, y + 4.8, 1290.0, 1330.0, 0)])
    # Asta della maniglia esterna: sta fuori dal vetro. Cavo della maniglia interna: sta dentro.
    cima = 722.7 if variante == "buona" else 610.0
    lunga = asta(A(325.0 + q["altezza"] + 0.05, 97.0, 1275.0), A(cima, 97.0, 1275.0), 2.0, 16, 0.3)
    strada = [A(412.0, 70.5, 1224.4), A(420.0, 70.5, 1205.0), A(560.0, 67.0, 1150.0), A(632.0, 64.0, 1100.0), A(632.0, 57.5, 1064.3)]
    cavo = tubo(morbida(strada, 30.0, 6.0), q["diametro_cavo"] / 2, 12)
    grezzo = ZINCATO if variante == "buona" else ((0.30, 0.16, 0.08), 0.4, 0.9)
    return finito(ID, [(corpo, "scatola", PLASTICA_NERA), (f, "forchetta", grezzo), (lunga, "asta", ZINCATO), (cavo, "cavo", ((0.05, 0.05, 0.055), 0.0, 0.6))])


if __name__ == "__main__":
    genera(ID, crea)
