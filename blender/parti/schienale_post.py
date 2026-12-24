"""Schienale posteriore, ribaltabile in avanti. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import M, PIEDE_SCH_P, RECLINA_P, TESSUTO, finito, genera, quote  # noqa: E402
from comune import uv_cubica  # noqa: E402
from sedile_ant import imbottito, schienale  # noqa: E402

ID = "schienale_post"


def crea(variante="buono"):
    q = quote(ID)
    k = q["larghezza"] / 2
    o = imbottito([schienale(PIEDE_SCH_P, RECLINA_P, quote("sedile_post")["altezza_schienale"], M - k, M + k, q["spessore"])], 11.0)
    uv_cubica(o, 60)
    return finito(ID, [(o, "tessuto", TESSUTO)], 60)


if __name__ == "__main__":
    genera(ID, crea)
