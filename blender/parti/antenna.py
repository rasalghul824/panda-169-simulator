"""Antenna sul tetto: base di gomma, stelo inclinato, codolo filettato e amplificatore sotto la lamiera. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import giro, tubo  # noqa: E402
from elettrico import ANTENNA_Z, DIETRO, MEZZERIA, SOTTO_ANTENNA, SU, V, asse_antenna, asta, finito, fondi, genera, meno, presa, quote  # noqa: E402
from minuteria import gambo  # noqa: E402
from superfici import tetto  # noqa: E402
from plancia import scatola  # noqa: E402

ID = "antenna"


def crea(variante="buona"):
    q, n = quote(ID), asse_antenna()
    c, r = V((-tetto(ANTENNA_Z, 0.0), MEZZERIA, ANTENNA_Z)), q["diametro_base"] / 2
    base = giro([(0, 0.1), (r, 0.1), (r, 2.5), (9.5, 11.0), (6.0, 18.0), (0, 18.0)], c, n, 48)
    v = (SU * 0.80 + DIETRO * 0.60).normalized()
    piede = c + n * 9.0
    meno(base, [asta(piede, piede + v * 60.0, 3.3, 32, 0)])
    stelo = asta(piede + v * 0.2, piede + v * 60.0, 3.1, 32, 0.4)
    fondi(stelo, asta(piede + v * 55.0, piede + v * q["lunghezza"], 1.6, 20, 0.6))
    fondi(stelo, asta(piede + v * (q["lunghezza"] - 4.0), piede + v * (q["lunghezza"] + 1.0), 2.6, 20, 0.8))
    codolo = giro([*gambo(q["diametro_filetto"] / 2, q["passo_filetto"], 12.0), (0, 0.05), (0, -12.0)], c, n, 48)
    su, y = 1258.5, MEZZERIA
    ampli = scatola(su - 5.5, su + 5.5, y + 20.0, y + 40.2, ANTENNA_Z - 11.0, ANTENNA_Z + 11.0, 0.8)
    fondi(ampli, presa("P25", 8.4))
    fine = c - n * 13.3
    fondi(ampli, tubo([fine, fine - n * 1.6 + V((0, 5.0, 0)), V((-su, y + 14.0, ANTENNA_Z)), V((-su, y + 22.0, ANTENNA_Z))], 1.2, 12))
    ferro = ((0.70, 0.70, 0.70), 1.0, 0.35) if variante == "buona" else ((0.35, 0.50, 0.42), 0.6, 0.8)
    return finito(ID, [(base, "base", ((0.03, 0.03, 0.032), 0.0, 0.8)), (stelo, "stelo", ((0.05, 0.05, 0.055), 0.3, 0.5)), (codolo, "codolo", ferro), (ampli, "amplificatore", ((0.06, 0.06, 0.065), 0.0, 0.6))])


if __name__ == "__main__":
    genera(ID, crea)
