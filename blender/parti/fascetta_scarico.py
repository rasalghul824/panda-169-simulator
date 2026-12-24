"""Fascetta a U con sella. Origine sull'asse del tubo, che corre lungo z; gambe verso +y."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scarico import DX, FACCIA_SELLA, FASE, Point, QF, RAGGIO_U, SU, VISSUTO, Vector, asta, box, filetto, finito, fondi, genera, giro, math, meno, piastra, tubo  # noqa: E402
from minuteria import ZINCO  # noqa: E402

ID = "fascetta_scarico"


def crea(variante="nuova"):
    r, p, w, sporge = QF["diametro_filetto"] / 2, QF["passo_filetto"], QF["larghezza_sella"], 11.0
    R, fine = RAGGIO_U, FACCIA_SELLA + sporge
    arco = [Vector((R * math.cos(a), -R * math.sin(a), 0)) for a in (math.pi * k / 24 for k in range(25))]
    u = tubo([Vector((R, 14, 0)), *arco, Vector((-R, 14, 0))], r - 0.05, 24)
    for s in (1, -1):
        f = filetto(r, p, -(fine - 14) + FASE - p / 2, -2, -(fine - 14) + FASE)
        gamba = giro([(0, 0), (r - 0.05, 0), (r - 0.05, 1), *[(a, -z) for a, z in reversed(f)], (r - 1.1, fine - 14), (0, fine - 14)], SU * s * R + DX * 13.99, DX, 32)
        fondi(u, gamba)
    # Sella: lamiera spessa che abbraccia il tubo dalla parte dei dadi.
    foro = QF["diametro"] / 2 - 0.42
    s = box(-R - 11, 15.5, R + 11, FACCIA_SELLA - 0.05).difference(Point(0, 0).buffer(foro, 48))
    sella = piastra(list(s.exterior.coords)[:-1], (0, 0, -w / 2), (1, 0, 0), (0, 1, 0), w, 0.6)
    meno(sella, [asta(SU * v * R + DX * 5, SU * v * R + DX * 50, r + 0.4, 32, 0.1) for v in (1, -1)])
    colore = ZINCO if variante == "nuova" else VISSUTO
    return finito(ID, [(u, "staffa", colore), (sella, "sella", colore)])


if __name__ == "__main__":
    genera(ID, crea)
