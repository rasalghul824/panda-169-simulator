"""Tratto di montante della porta con i due dadi saldati per la traversa. In sede, lato destro. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from plancia import DX, FLANGIA, GIOCO, S_FLANGIA, S_MONTANTE, SX, VITI_MONTANTE, Y_MONTANTE, dado_saldato, filettato, finito, fondi, genera, meno, quote, scatola  # noqa: E402
from scocca import VERNICE  # noqa: E402

ID = "montante_plancia"


def crea(variante="sano"):
    q = quote(ID)
    z0, s, y = FLANGIA[2] - 0.0, S_MONTANTE, Y_MONTANTE
    z1, su0 = z0 + q["larghezza"], 545.0
    su1 = su0 + q["altezza"]
    o = scatola(su0, su1, y, y + 30.0, z0, z1, 1.0)
    meno(o, [scatola(su0 - 5, su1 + 5, y + s, y + 40.0, z0 + s, z1 - s, 0)])
    for p in VITI_MONTANTE:
        fondi(o, dado_saldato(p, SX, "vite_traversa_plancia", 2 * GIOCO + S_FLANGIA + s))
    meno(o, [filettato(p, SX, "vite_traversa_plancia") for p in VITI_MONTANTE])
    return finito(ID, [(o, "vernice_scocca", VERNICE)])


if __name__ == "__main__":
    genera(ID, crea)
