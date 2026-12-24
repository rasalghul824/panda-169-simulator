"""Gancio che tiene il coperchio del filtro. x e z in sede, y centrato sul gancio."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import ACCIAIO, GIOCO, SU_GANCI, Z0, finito, genera, quote, scatola, somma  # noqa: E402

ID = "gancio_filtro"


def crea(variante="nuovo"):
    q = quote(ID)
    m, s = q["larghezza"] / 2, q["spessore"]
    z, basso, alto = Z0 - 6.0, SU_GANCI[0] - GIOCO, SU_GANCI[1] - 2.0 + GIOCO
    corpo = somma([scatola(basso - s - 5, alto + s, -m, m, z - s, z, 0.3), scatola(alto, alto + s, -m, m, z - s, z + 4.5, 0.3), scatola(basso - s, basso, -m, m, z - s, z + 4.0, 0.3)])
    return finito(ID, [(corpo, "acciaio", ACCIAIO)])


if __name__ == "__main__":
    genera(ID, crea)
