"""Coperchio di plastica alla base del parabrezza: scarica l'acqua e lascia entrare l'aria. Sta in un avvallamento: aprendosi, il bordo dietro del cofano gli gira sopra. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import A, IND, M, PLASTICA_NERA, SU, finito, genera, lin, meno, quote, scatola, tra  # noqa: E402

ID = "griglia_parabrezza"


def crea(variante="buona"):
    s = quote(ID)["spessore"]
    dd = lin(-585.0, 585.0, 21)
    f = lambda g: [[A(750.0 - 26.0 * (d / 645.0) ** 2 + 19.0 * k / 4 - g, M + d, 168.0 + (54.0) * k / 4) for k in range(5)] for d in dd]  # noqa: E731
    o = tra(f(0.0), f(s))
    meno(o, [scatola(700.0, 800.0, M - 420.0 + 16 * k, M - 412.0 + 16 * k, 178.0, 208.0, 0) for k in range(16)])
    from tergi import PERNI, PIANO                    # passano i due perni del tergicristallo
    from auto import asta
    meno(o, [asta(PIANO.p(u, v, -60.0), PIANO.p(u, v, 20.0), 14.0, 40, 0) for u, v, _ in PERNI.values()])
    if variante != "buona":
        meno(o, [scatola(700.0, 800.0, M - 300.0, M - 262.0, 150.0, 190.0, 0)])
    return finito(ID, [(o, "plastica", PLASTICA_NERA)], 40)


if __name__ == "__main__":
    genera(ID, crea)
