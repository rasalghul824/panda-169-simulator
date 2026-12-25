"""Manovella dell'alzacristallo della porta dietro destra: mozzo, braccio, pomello. In sede, braccio in basso."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import A, DX, DZ_ALZA, PANNELLO, PLASTICA_NERA, PORTA, SU_TAMBURO, Z_TAMBURO, asta, finito, fondi, genera, meno, nella_porta, quote, scatola  # noqa: E402

ID = "manovella_vetro"


def crea(variante="buona"):
    q = quote(ID)
    su, z = SU_TAMBURO, Z_TAMBURO + DZ_ALZA
    y = nella_porta(su, z) - (PANNELLO - PORTA) - quote("pannello_porta_post")["spessore"] - 1.0      # faccia del pannello
    r = q["lunghezza_braccio"]
    o = asta(A(su, y - 15.0, z), A(su, y, z), 13.0, 40, 1.5)
    fine = su - (r if variante == "buona" else r * 0.45)
    fondi(o, scatola(fine, su, y - 14.0, y - 7.0, z - 6.5, z + 6.5, 2.0))
    if variante == "buona":
        fondi(o, asta(A(fine, y - 32.0, z), A(fine, y - 7.5, z), 8.0, 32, 2.0))
    meno(o, [asta(A(su, y - 11.0, z), A(su, y + 9.0, z), 5.2, 32, 0)])
    return finito(ID, [(o, "plastica", PLASTICA_NERA)])


if __name__ == "__main__":
    genera(ID, crea)
