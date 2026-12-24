"""Condotto basso: prende l'aria dietro la scatola e la scarica ai due lati della leva del cambio. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from plancia import BOCCA_PIEDI, CONDOTTO, PIEDI, SCARICHI_PIEDI, T, Y_PIEDI, finito, genera, lamiera, meno, profilo, scatola  # noqa: E402
from comune import rientra  # noqa: E402

ID = "condotto_piedi"


def crea(variante="buono"):
    o = profilo(PIEDI, *Y_PIEDI, 0.3)
    vuoti = [profilo(rientra(PIEDI, T), Y_PIEDI[0] + T, Y_PIEDI[1] - T), scatola(max(BOCCA_PIEDI[2], PIEDI[0][1] + T), PIEDI[1][1] - T, BOCCA_PIEDI[0], BOCCA_PIEDI[1], 560, 575, 0)]
    vuoti += [scatola(340, 365, a, c, PIEDI[0][0] + T, 590.0, 0) for a, c in SCARICHI_PIEDI]
    return finito(ID, [(meno(o, vuoti), "plastica", CONDOTTO)])


if __name__ == "__main__":
    genera(ID, crea)
