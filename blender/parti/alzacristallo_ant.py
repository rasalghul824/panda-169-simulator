"""Alzacristallo elettrico della porta davanti destra (N61): guida, corsoio, guaine e motorino. In sede, vetro alzato; il sinistro (N60) lo specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from alzacristallo import A, AV, PLASTICA_NERA, SU_TAMBURO, ZINCATO, Z_TAMBURO, asta, base_meccanismo, corsoio, filo, finito, fondi, guaine, guida  # noqa: E402
from elettrico import terna_porta, tondo as rettangolo  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "alzacristallo_ant"
Y_MOTORE = 82.0
SPINA = A(SU_TAMBURO, Y_MOTORE, 631.8)              # faccia del connettore, guarda avanti


def crea(variante="buono"):
    q = quote(ID)
    r = q["diametro_motorino"] / 2
    base, _ = base_meccanismo(0.0, 37.0)
    fondi(base, asta(A(SU_TAMBURO, Y_MOTORE, 750.0), A(SU_TAMBURO, Y_MOTORE, 724.0), r + 1.5, 40, 0.5))
    motore = asta(A(SU_TAMBURO, Y_MOTORE, 723.9), A(SU_TAMBURO, Y_MOTORE, 641.0), r, 40, 2.0)
    fondi(motore, terna_porta(SPINA, AV).lastra(rettangolo(7.1, 5.1, 1.2, 3), -12.0, 0, 0.3))
    alta, bassa = guaine(0.0)
    return finito(ID, [(guida(0.0), "guida", ZINCATO), (corsoio(0.0, variante != "buono"), "corsoio", ((0.75, 0.75, 0.72), 0.0, 0.5)), (base, "riduttore", PLASTICA_NERA), (motore, "motorino", ((0.45, 0.45, 0.46), 1.0, 0.4)),
                       (alta, "guaina_alta", ((0.05, 0.05, 0.055), 0, 0.6)), (bassa, "guaina_bassa", ((0.05, 0.05, 0.055), 0, 0.6)), (filo(0.0), "cavetto", ((0.6, 0.6, 0.6), 1.0, 0.3))])


if __name__ == "__main__":
    genera(ID, crea)
