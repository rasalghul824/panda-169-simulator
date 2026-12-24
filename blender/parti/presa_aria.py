"""Presa dell'aria fredda dietro la griglia, avvitata sulla traversa. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import AV, D_ARIA, GIOCO, IND, LUNGA_PRESA, PLASTICA_NERA, PRESA, SU, VITE_PRESA, asta, bocchettone, finito, fondi, foro, genera, giro, meno, quote, scatola  # noqa: E402

ID = "presa_aria"


def crea(variante="buona"):
    q = quote(ID)
    s, m, h = q["spessore"], q["larghezza"] / 2, q["altezza"] / 2
    c, z = -PRESA.x, PRESA.z
    corpo = scatola(c - h, c + h, PRESA.y - m, PRESA.y + m, z - 50, z, 5.0)
    fondi(corpo, giro(bocchettone(D_ARIA, LUNGA_PRESA), PRESA, IND, 64))
    y = VITE_PRESA.y
    piede = -VITE_PRESA.x - GIOCO
    fondi(corpo, scatola(piede - s, piede, PRESA.y + m - 12, y + 9, VITE_PRESA.z - 9, VITE_PRESA.z + 9, 0.5))
    fondi(corpo, scatola(piede - s + 0.3, c - h + 4, PRESA.y + m - 12, PRESA.y + m - 5, VITE_PRESA.z - 8, VITE_PRESA.z + 8, 0.5))
    meno(corpo, [scatola(c - h + s, c + h - s, PRESA.y - m + s, PRESA.y + m - s, z - 60, z - s, 3.0), asta(PRESA + AV * 8, PRESA + IND * 40, D_ARIA / 2 - 2.5, 64, 0.1),
                 foro(VITE_PRESA, SU, quote("vite_filtro_aria")["diametro_filetto"] / 2 + 0.5, 6)])
    return finito(ID, [(corpo, "plastica", PLASTICA_NERA)])


if __name__ == "__main__":
    genera(ID, crea)
