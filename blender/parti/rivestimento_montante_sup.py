"""Rivestimento alto del montante centrale destro: sottile, copre il nastro che sale. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import RIVESTIMENTO, finito, fondi, genera, meno, quote, scatola  # noqa: E402
from rivestimenti import P_SOPRA, SOPRA_M, box, conchiglia  # noqa: E402

ID = "rivestimento_montante_sup"


def crea(variante="buono"):
    z0, s0, z1, s1 = SOPRA_M.bounds
    aperto = box(z0 + 5, s0 - 50, z1 - 5, s0 + 6).union(box(z0 + 5, s1 - 6, z1 - 5, s1 + 50))       # il nastro entra sotto ed esce sopra
    o = conchiglia(SOPRA_M, P_SOPRA, 1.8, aperto)
    if variante != "buono":
        meno(o, [scatola(s1 - 40.0 - 9 * k, s1 + 9.0, -200.0, 200.0, 1318.0 + 11 * k, 1319.6 + 11 * k, 0) for k in range(3)])
    return finito(ID, [(o, "plastica", RIVESTIMENTO)], 40)


if __name__ == "__main__":
    genera(ID, crea)
