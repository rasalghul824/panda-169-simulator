"""I tre cavi tra comandi e sportelli: miscela, direzione, ricircolo. In sede. La fune non segue la leva."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import A, CHIOCCIOLA, CURSORE, IND, MANOPOLE, PANNELLO, PERNO_ALTO, PERNO_M, PERNO_R, SU, SU_MANOPOLE, Y_LEVE, finito, fondi, genera, morbida, quote, tubo  # noqa: E402

ID = "cavi_riscaldatore"


def crea(variante="buoni"):
    q = quote(ID)
    r, f = q["diametro_guaina"] / 2, q["diametro_fune"] / 2
    z = PANNELLO[4] - 30
    y = Y_LEVE[0] - 4.0
    strade = {
        "miscela": ([A(SU_MANOPOLE, MANOPOLE["manopola_temperatura"] - 8, z), A(SU_MANOPOLE + 4, -752, z - 6), A(560, -752, 600), A(582, y - 3, 520), A(582, y, PERNO_M[1] + 24)], ((0.10, 0.40, 0.75), 0.0, 0.5)),
        "direzione": ([A(SU_MANOPOLE, MANOPOLE["manopola_aria"] - 8, z), A(560, -645, 690), A(576, -752, 604), A(610, -752, 578), A(664, y, 582), A(664, y, PERNO_ALTO[1] + 24)], ((0.80, 0.62, 0.10), 0.0, 0.5)),
        "ricircolo": ([A(CURSORE[0], CURSORE[1], z + 6), A(CURSORE[0], CURSORE[1] + 12, z - 4), A(578, -600, 600), A(600, -552, 578), A(640, -540, 578), A(700, -540, 562), A(714, -540, 470), A(696, CHIOCCIOLA[1] + 12, 392), A(696, CHIOCCIOLA[1] + 12, PERNO_R[1] + 22)], ((0.12, 0.50, 0.22), 0.0, 0.5)),
    }
    voci = []
    for k, (n, (p, colore)) in enumerate(strade.items()):
        if variante != "buoni" and n == "miscela":
            p = [*p[:-1], p[-1] + SU * 16 + IND * 8]
        l = morbida(p, 26.0, 3.0)
        o = tubo(l, r, 16)
        v, u = (l[-1] - l[-2]).normalized(), (l[0] - l[1]).normalized()
        fondi(o, tubo([l[-1] - v * 3, l[-1] + v * 14], f, 10))
        fondi(o, tubo([l[0] - u * 3, l[0] + u * 5], f, 10))
        voci.append((o, n, colore))
    return finito(ID, voci)


if __name__ == "__main__":
    genera(ID, crea)
