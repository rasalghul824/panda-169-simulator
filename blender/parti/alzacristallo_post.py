"""Alzacristallo a manovella della porta dietro destra: guida, corsoio, guaine e tamburo col perno che esce dal pannello. In sede, vetro alzato; il sinistro lo specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from alzacristallo import A, DZ_ALZA, PLASTICA_NERA, SU_TAMBURO, ZINCATO, Z_TAMBURO, asta, base_meccanismo, corsoio, filo, finito, fondi, guaine, guida  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "alzacristallo_post"


def crea(variante="buono"):
    q, z = quote(ID), Z_TAMBURO + DZ_ALZA
    base, y = base_meccanismo(DZ_ALZA, 22.0)
    perno = asta(A(SU_TAMBURO, y - 0.05, z), A(SU_TAMBURO, y - q["sporgenza_perno"], z), 5.0, 24, 0.5)
    alta, bassa = guaine(DZ_ALZA)
    return finito(ID, [(guida(DZ_ALZA), "guida", ZINCATO), (corsoio(DZ_ALZA, variante != "buono"), "corsoio", ((0.75, 0.75, 0.72), 0.0, 0.5)), (base, "tamburo", PLASTICA_NERA), (perno, "perno", ZINCATO),
                       (alta, "guaina_alta", ((0.05, 0.05, 0.055), 0, 0.6)), (bassa, "guaina_bassa", ((0.05, 0.05, 0.055), 0, 0.6)), (filo(DZ_ALZA), "cavetto", ((0.6, 0.6, 0.6), 1.0, 0.3))])


if __name__ == "__main__":
    genera(ID, crea)
