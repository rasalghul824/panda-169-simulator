"""Corona del differenziale, avvitata alla sua scatola. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import C, CORONA, DIFF, G, TEMPRATO, TEMPRATO_VECCHIO, VITI_CORONA, finale, genera, meno, pezzo  # noqa: E402

ID = "corona_differenziale"


def crea(variante="nuova"):
    o, rf = finale(False, variante != "nuova")
    s0, s1 = CORONA
    # Disco piu' sottile tra denti e viti; appoggia sulla flangia della scatola a s = 273,5.
    utensili = [G(DIFF, [(50, s0 - 3), (rf - 4, s0 - 3), (rf - 4, 273.5), (50, 273.5)]), G(DIFF, [(50, 283), (rf - 4, 283), (rf - 4, s1 + 3), (50, s1 + 3)]), C(DIFF, s0 - 6, s1 + 6, 52.05, 128, 0.1)]
    meno(o, utensili + [C(v, s0 - 6, s1 + 6, 5.2, 32, 0.1) for v in VITI_CORONA])
    return pezzo(ID, [(o, "acciaio", TEMPRATO if variante == "nuova" else TEMPRATO_VECCHIO)])


if __name__ == "__main__":
    genera(ID, crea)
