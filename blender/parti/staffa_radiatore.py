"""Staffa alta del radiatore: lamiera a L col foro del gommino, avvitata dietro la traversa superiore. In sede in altezza e profondita'; y = 0 sull'asse del piolo."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scocca import A, IND, NERO_LAMIERA, PIOLI, R_GOMMINO, SU, SU_VITE_STAFFA, Z_PIOLI, Z_STAFFE, finito, fondi, foro, genera, meno, nella_gola, quote, scatola  # noqa: E402

ID = "staffa_radiatore"


def crea(variante="nuova"):
    s = quote(ID)["spessore"]
    a, c = nella_gola(0)
    o = scatola(a, SU_VITE_STAFFA + 13, -23, 11, Z_STAFFE, Z_STAFFE + s, 0.4)
    fondi(o, scatola(a, c, -23, 11, Z_STAFFE + 0.5, Z_PIOLI + 20, 0.3))
    meno(o, [foro(A((a + c) / 2, 0, Z_PIOLI), SU, R_GOMMINO, 6), foro(A(SU_VITE_STAFFA, -6, Z_STAFFE), IND, 3.5, 6)])
    return finito(ID, [(o, "vernice", NERO_LAMIERA)])


if __name__ == "__main__":
    genera(ID, crea)
