"""Telaio: guida davanti le tre aste e porta il fulcro della leva di retro. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import ACCIAIO_SCURO, ASTE, C, DX, FULCRO, L, P, SECONDARIO, SU, VITI_TELAIO, Z_ASTE, cil, fondi, genera, meno, passante, pezzo, quote, scatola, tondo, unary_union  # noqa: E402

ID = "telaio_forcelle"


def crea(variante="nuovo"):
    s0, s1 = 297.0, 297.0 + quote(ID)["spessore"]
    z, s = FULCRO
    sagoma = unary_union([tondo((u, Z_ASTE), 9) for u in ASTE.values()] + [tondo(v, 9) for v in VITI_TELAIO] + [tondo((69, z), 7.5)]).convex_hull.difference(tondo(SECONDARIO, 63, 64))
    o = L(sagoma, s0, s1)
    for u in ASTE.values():
        fondi(o, C((u, Z_ASTE), s0 + 2, 309, 7.8, 32, 0.4))
    fondi(o, scatola(66.4, 74, -s - 8, -s0 - 2, z - 6, z + 6, 0.6))
    fondi(o, cil(P(0, -s, z), SU, 58.0, 70, 4.5, 32, 0.4))
    meno(o, [C((u, Z_ASTE), s0 - 8, 320, 5.55, 48, 0.1) for u in ASTE.values()] + [passante(P(u, -s0, zv), DX, 4.3, -10, 20) for u, zv in VITI_TELAIO])
    return pezzo(ID, [(o, "acciaio", ACCIAIO_SCURO)])


if __name__ == "__main__":
    genera(ID, crea)
