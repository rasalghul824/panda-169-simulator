"""Tampone destro del cofano: gommino avvitato nell'ossatura, tocca la traversa. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from carrozzeria import A, FELTRO, GIOCO, QT_, SU, TAMPONI, TELAIO, ZINCATO, Z_TAMPONI, asta, finito, fondi, genera, linea  # noqa: E402

ID = "tampone_cofano"


def crea(variante="nuovo"):
    y, r = TAMPONI[1], QT_["diametro"] / 2
    sotto = TELAIO[1] + GIOCO + (0 if variante == "nuovo" else 4.0)
    sede = linea(Z_TAMPONI) - 7.0 - 20.4                  # faccia bassa dell'ossatura a quella distanza dalla mezzeria
    corpo = asta(A(sotto, y, Z_TAMPONI), A(sede - 2.5, y, Z_TAMPONI), r, 40, 1.5)
    fondi(corpo, asta(A(sotto + 5, y, Z_TAMPONI), A(sede + 6.0, y, Z_TAMPONI), 3.0, 24, 0.4))
    return finito(ID, [(corpo, "gomma", FELTRO)])


if __name__ == "__main__":
    genera(ID, crea)
