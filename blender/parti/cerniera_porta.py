"""Cerniera della porta destra: ala avvitata al montante, ala avvitata alla porta, perno. Origine: altezza del perno, y e z dell'auto. La sinistra la specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import A, ALA_MOBILE, DX, FACCIA_PORTA, GIOCO, IND, NERO_TELAIO, S_ALA, SU, SX, VITE_PORTA, VITI_CERNIERE, Vector, Y_CERNIERE, ZINCATO, Z_CERNIERE, asta, finito, fondi, foro, genera, meno, piastra, scatola  # noqa: E402

ID = "cerniera_porta"


def crea(variante="buona"):
    y, z = Y_CERNIERE, Z_CERNIERE[0]
    f = FACCIA_PORTA + GIOCO
    # Ala fissa: piastra sul montante, gomito, meta' bassa del perno.
    fissa = scatola(-28, 28, 34.0, 73.0, f, f + S_ALA, 0.6)
    gomito = [(f + 1.3, 63.0), (z + 2.0, 63.0), (z + 2.0, y - 0.7), (z - 3.0, y - 0.7), (z - 3.0, 72.0), (f + 1.3, 72.0)]
    fondi(fissa, piastra(gomito, (25.5, 0, 0), IND, DX, 24.1, 0.6))
    fondi(fissa, asta(A(-26, y, z), A(-1.0, y, z), 6.0, 40))
    fondi(fissa, asta(A(-3.0, y, z), A(25.0, y, z), 3.0, 32, 0.3))
    meno(fissa, [foro(Vector((p.x + 160.0, p.y, p.z)), IND, 4.6, 14) for p in VITI_CERNIERE[:2]])
    # Ala mobile: piastra dietro la faccia interna della porta, braccio, meta' alta del perno (boccola).
    gioco = 0.15 if variante == "buona" else 0.9
    y0, y1 = ALA_MOBILE
    mobile = scatola(-22, 24, y0, y1, 436.0, 490.0, 0.6)
    gomito = [(z - 2.0, y0 + 0.4), (450.0, y0 + 0.4), (450.0, y1 - 0.4), (z + 2.7, y1 - 0.4), (z + 2.7, y - 0.7), (z - 2.0, y - 0.7)]
    fondi(mobile, piastra(gomito, (-1.5, 0, 0), IND, DX, 21.9, 0.6))
    fondi(mobile, asta(A(1.0, y, z), A(24.0, y, z), 6.0, 40))
    meno(mobile, [asta(A(-5.0, y, z), A(40.0, y, z), 3.0 + gioco, 32, 0.1), foro(A(0, VITE_PORTA[0].y, VITE_PORTA[0].z), DX, 4.6, 14)])
    return finito(ID, [(fissa, "fissa", NERO_TELAIO), (mobile, "mobile", ZINCATO)])


if __name__ == "__main__":
    genera(ID, crea)
