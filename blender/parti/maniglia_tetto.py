"""Maniglia sopra la porta. Origine tra le due viti, sotto le teste; lato destro. +Y del pezzo in auto = verso la porta."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import A, DX, IND, RIVESTIMENTO, SU, SX, Vector, asta, finito, fondi, foro, genera, meno, quote, scatola  # noqa: E402
from auto import tubo  # noqa: E402
from comune import interseca  # noqa: E402
from rivestimenti import Fianco, LAMIERA, SOTTO_MAN, SU_MAN, Z_MANIGLIE, box, dentro  # noqa: E402

ID = "maniglia_tetto"


def crea(variante="buona"):
    q = quote(ID)
    m, f = q["interasse"] / 2, q["sporge"]
    zc = Z_MANIGLIE["post"]                         # nasce sopra la porta dietro, poi si riporta all'origine
    o0 = dentro(zc, SU_MAN, SOTTO_MAN)
    punto = lambda z, giu, fuori: Vector((o0.x + giu, o0.y - fuori, zc + z))  # noqa: E731
    o = tubo([punto(z, g, u) for z, g, u in ((-m, 6, 9), (-m, 20, f - 18), (-m + 9, 27, f - 9), (-m + 26, 31, f - 7), (0, 33, f - 7), (m - 26, 31, f - 7), (m - 9, 27, f - 9), (m, 20, f - 18), (m, 6, 9))], 7.0, 24)
    tappi = []
    for v in (-1, 1):
        p = punto(v * m, 0, 0)
        # Piede: la faccia sotto la vite e' piana, quella contro la lamiera ne segue la pendenza.
        b = scatola(SU_MAN - 17.0, SU_MAN + 15.0, o0.y - 13.0, o0.y + 30.0, p.z - 14.0, p.z + 14.0, 2.5)
        interseca(b, Fianco.lastra(LAMIERA + 1.0, 160.0, box(p.z - 40, SU_MAN - 60, p.z + 40, SU_MAN + 24)))
        fondi(o, b)
    for v in (-1, 1):
        p = punto(v * m, 0, 0)
        meno(o, [asta(p + DX * 0.03, p + SX * 40.0, 7.6, 36, 0), foro(p, DX, 2.75, 20)])
        if variante == "buona" or v < 0:
            tappi.append((asta(p + SX * 6.0, p + SX * 14.4, 7.3, 36, 0.5), "tappo_davanti" if v < 0 else "tappo_dietro", RIVESTIMENTO))
    voci = [(o, "plastica", RIVESTIMENTO), *tappi]
    fine = finito(ID, voci)
    from mathutils import Matrix
    from superfici import b as in_blender
    fine.data.transform(Matrix.Translation(-in_blender(o0) * 0.001))
    return fine


if __name__ == "__main__":
    genera(ID, crea)
