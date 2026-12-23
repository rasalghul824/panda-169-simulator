"""Gruppo ABS: blocco idraulico con sei bocche, motore della pompa, centralina elettronica e staffa. Nasce in sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import ALLUMINIO, PLASTICA, asta, blocco, bocca, finito, giro, meno, somma  # noqa: E402
from freni import ABS, AVANTI, DX, MEZZI_ABS, SU, porta_abs  # noqa: E402
from minuteria import ZINCO, genera, quote  # noqa: E402
from mathutils import Vector  # noqa: E402

ID = "centralina_abs"


def crea(variante="nuova"):
    q = quote(ID)
    a, h, k = MEZZI_ABS
    corpo = meno(blocco(ABS, MEZZI_ABS, 1.5), [bocca(porta_abs(i, d), SU) for i in range(3) for d in (False, True)])
    r = q["diametro_motore"] / 2
    motore = giro([(0, k + 0.05), (r + 3, k + 0.05), (r + 3, k + 5), (r, k + 6), (r, k + 52), (r - 5, k + 57), (0, k + 57)], ABS, AVANTI, 64)
    scatola = somma([blocco(ABS + Vector((4, 0, k + 17.05)), (a + 2, h + 4, 17), 3), blocco(ABS + Vector((14, -h - 14, k + 17)), (22, 14, 13), 2)])
    staffa = somma([blocco(ABS + Vector((a + 1.55, 0, -4)), (1.5, h + 16, k + 2), 0.4), blocco(ABS + Vector((a + 26, h + 14.5, -4)), (26, 1.5, k + 2), 0.4), blocco(ABS + Vector((a + 26, -h - 14.5, -4)), (26, 1.5, k + 2), 0.4)])
    guasta = variante != "nuova"
    return finito(ID, [(corpo, "alluminio", ALLUMINIO), (motore, "motore", ((0.12, 0.12, 0.125), 0.9, 0.4)), (scatola, "centralina", PLASTICA if not guasta else ((0.12, 0.10, 0.07), 0, 0.9)), (staffa, "staffa", ZINCO)])


if __name__ == "__main__":
    genera(ID, crea)
