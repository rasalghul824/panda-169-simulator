"""Cavo del freno a mano dalla scocca al piatto posteriore. La parte dentro il freno e' `cavo_freno_mano_post`.

Destro e sinistro sono due ricambi di lunghezza diversa: qui sono due varianti, ognuna gia' in sede.
"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import GOMMA, blocco, finito, giro, meno, tubo  # noqa: E402
from comune import sottrai  # noqa: E402
from freni import cavo  # noqa: E402
from minuteria import ZINCO, genera, quote  # noqa: E402
from mathutils import Vector  # noqa: E402

ID = "cavo_freno_mano"


def crea(variante="destro"):
    q = quote(ID)
    dx = variante == "destro"
    linea, fermo, aggancio = cavo(1 if dx else -1, q["lunghezza" if dx else "lunghezza_sinistra"], q["lunghezza_guaina" if dx else "lunghezza_guaina_sinistra"])
    rg, rf = q["diametro_guaina"] / 2, q["diametro_fune"] / 2
    guaina = tubo(linea, rg, 16)
    capo = giro([(0, 0), (8, 0), (8, 5), (6.5, 6), (6.5, 9), (8, 10), (8, 14), (7, 24), (0, 24)], fermo + Vector((0, 0, 24)), (0, 0, -1), 32)
    sottrai(capo, tubo([fermo + Vector((0, 0, 60)), fermo - Vector((0, 0, 0.05))], rg + 0.25, 32))
    sottrai(capo, tubo([fermo + Vector((0, 0, 30)), fermo - Vector((0, 0, 30))], rf + 0.4, 24))
    fune = tubo([fermo - Vector((0, 0, 0.1)), aggancio], rf, 12)
    fermacavo = giro([(rf + 0.05, 0), (5, 0), (5, 7), (rf + 0.05, 7)], aggancio, (0, 0, 1), 24)
    return finito(ID, [(guaina, "guaina", GOMMA), (capo, "capo", ZINCO), (fune, "fune", ((0.45, 0.45, 0.46), 1.0, 0.45)), (fermacavo, "fermacavo", ZINCO)])


if __name__ == "__main__":
    genera(ID, crea)
