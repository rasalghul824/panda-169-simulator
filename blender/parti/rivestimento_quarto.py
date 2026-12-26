"""Rivestimento attorno al finestrino posteriore destro: copre l'arrotolatore, fessura del nastro, appoggio della mensola. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import RIVESTIMENTO, finito, fondi, genera, meno, quote, scatola  # noqa: E402
from interni import pelle  # noqa: E402
from rivestimenti import FESSURA, LAMIERA, box, P_QUARTO, QUARTO, Z_ARR, conchiglia  # noqa: E402

ID = "rivestimento_quarto"


def crea(variante="buono"):
    o = conchiglia(QUARTO, P_QUARTO, quote(ID)["spessore"], box(2524.0, 1080.0, 2574.0, 1200.0).union(box(2514.0, 700.0, 2560.0, 814.0)), [FESSURA], LAMIERA + 2.5)       # in alto e in basso passa il fascio del portellone
    # Appoggio sotto la mensola: una mensolina, dietro la fessura.
    if variante == "buono":
        y = pelle(2560.0, 856.0) - P_QUARTO
        m = scatola(845.0, 864.6, -168.0, y + 1.6, 2542.0, 2578.0, 1.0)
        meno(m, [scatola(840.0, 861.6, -165.5, y - 1.0, 2544.5, 2575.5, 0.3)])
        fondi(o, m)
    return finito(ID, [(o, "plastica", RIVESTIMENTO)], 40)


if __name__ == "__main__":
    genera(ID, crea)
