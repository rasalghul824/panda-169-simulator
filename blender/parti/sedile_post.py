"""Seduta posteriore: si alza per arrivare alla pompa della benzina. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import M, SX, TESSUTO, finito, genera, meno, quote, scatola  # noqa: E402
from comune import uv_cubica  # noqa: E402
from sedile_ant import cuscino, imbottito  # noqa: E402

ID = "sedile_post"


def crea(variante="buono"):
    q = quote(ID)
    k = q["larghezza"] / 2
    o = imbottito([cuscino(1575.0, 1968.0, 338.0, 338.0 + q["spessore"], M - k, M + k, 26.0)], 11.0)
    uv_cubica(o, 60)
    return finito(ID, [(o, "tessuto", TESSUTO)], 60)


if __name__ == "__main__":
    genera(ID, crea)
