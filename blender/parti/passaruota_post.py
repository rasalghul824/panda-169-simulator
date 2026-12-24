"""Passaruota posteriore destro: la calotta di lamiera sopra la ruota, tra longherone e fiancata. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cellula import A, DX, RUOTA_P, VERNICE, Y_DUOMO, asta, finito, fondi, genera, meno, quote, scatola  # noqa: E402

ID = "passaruota_post"


def crea(variante="unico"):
    s = quote(ID)["spessore"]
    z, su, r = RUOTA_P
    r += 24.0
    o = asta(A(su, Y_DUOMO, z), A(su, 26.0, z), r, 160, 0.1)
    meno(o, [asta(A(su, Y_DUOMO + s, z), A(su, 60.0, z), r - s, 160, 0.1), scatola(-600.0, 326.0, -400.0, 200.0, 1800.0, 2800.0, 0)])
    from cablaggi import passaggio
    meno(o, [passaggio()])                          # foro per i fili del fanale
    return finito(ID, [(o, "vernice_scocca", VERNICE)])


if __name__ == "__main__":
    genera(ID, crea)
