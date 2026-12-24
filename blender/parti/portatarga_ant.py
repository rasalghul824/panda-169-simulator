"""Portatarga: cornice di plastica tra targa e paraurti. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from carrozzeria import A, DX, GIOCO, M, PLASTICA_NERA, QPT, QTG, SU, SU_TARGA, VITI_TG, Z_TARGA, Vector, asta, finito, foro, genera, meno, piastra, quote, scatola  # noqa: E402
from carrozzeria import AV  # noqa: E402
from elettrico import tondo  # noqa: E402

ID = "portatarga_ant"


def crea(variante="nuovo"):
    s = QPT["spessore"]
    a, h = QPT["larghezza"] / 2, QPT["altezza"] / 2
    corpo = piastra(tondo(a, h, 6, 4), (-SU_TARGA, M, Z_TARGA - s - QTG["spessore"] - 1.0), DX, SU, s + QTG["spessore"] + 1.0, 0.6)
    # Incavo per la targa e finestre di alleggerimento.
    vuoti = [piastra(tondo(QTG["larghezza"] / 2 + 0.6, QTG["altezza"] / 2 + 0.6, 4, 4), (-SU_TARGA, M, Z_TARGA - s - 20), DX, SU, 20, 0)]
    vuoti += [scatola(SU_TARGA - 36, SU_TARGA + 36, M + d - 38, M + d + 38, Z_TARGA - 20, Z_TARGA + 10, 2) for d in (-84, 0, 84)]
    vuoti += [foro(p, v, quote("vite_autofilettante")["diametro_filetto"] / 2 + 0.4, 9) for p, v in VITI_TG]
    if variante != "nuovo":
        p = VITI_TG[1][0]
        vuoti.append(piastra([(0, 0), (3, 0), (26, 38), (25, 80), (23, 80), (23, 38)], (p.x, p.y, Z_TARGA - 15), DX, SU, 20, 0))
    meno(corpo, vuoti)
    return finito(ID, [(corpo, "plastica", PLASTICA_NERA)])


if __name__ == "__main__":
    genera(ID, crea)
