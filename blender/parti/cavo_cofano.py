"""Cavo di apertura: guaina lunga come da catalogo, fune, leva sotto la plancia a sinistra. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from carrozzeria import A, CAVO_DA, DX, M, PLASTICA_NERA, QK, RUGGINE, SX, Vector, ZINCATO, asta, blocco, finito, fondi, genera, meno, percorso_cavo, piastra, tubo  # noqa: E402

ID = "cavo_cofano"


def crea(variante="nuovo"):
    r = QK["diametro_guaina"] / 2
    p = percorso_cavo()
    guaina = tubo(p, r, 16)
    fuori = [CAVO_DA + DX * d for d in (0.1, 15.0, 29.0)]
    fune = tubo(fuori, 0.9 if variante == "nuovo" else 0.6, 10)
    fondi(fune, asta(CAVO_DA + DX * 26, CAVO_DA + DX * 31, 2.6, 24, 0.4))
    if variante != "nuovo":                         # fili rotti che si aprono
        for k in (-1, 0, 1):
            fondi(fune, tubo([CAVO_DA + DX * 10, CAVO_DA + DX * 15 + Vector((2.2, 0, 2.0 * k)), CAVO_DA + DX * 17 + Vector((4.5, 0, 3.5 * k))], 0.35, 8))
    fine, v = p[-1], (p[-1] - p[-2]).normalized()
    leva = asta(fine + v * 0.1, fine + v * 14, 7, 24, 0.6)
    fondi(leva, blocco(fine + v * 14 + Vector((0, 0, 8)), (4, 11, 22), 2))
    fondi(leva, blocco(fine + v * 14 + Vector((12, 0, 27)), (14, 11, 3), 1.5))
    return finito(ID, [(guaina, "guaina", PLASTICA_NERA), (fune, "fune", ZINCATO if variante == "nuovo" else RUGGINE), (leva, "leva", PLASTICA_NERA)])


if __name__ == "__main__":
    genera(ID, crea)
