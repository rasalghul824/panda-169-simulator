"""Anello di gomma tra collo del serbatoio e flangia della pompa. Asse lungo Z, centrato."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from alimentazione import GOMMA, finito, genera, quote, tornito  # noqa: E402

ID = "guarnizione_pompa"


def crea(variante="nuova"):
    q = quote(ID)
    k = 0.0 if variante == "nuova" else 1.0
    r0, r1, h = q["diametro_interno"] / 2 - k, q["diametro_esterno"] / 2 + k, q["altezza"] / 2 - 0.02
    o = tornito("anello", [(r0 + 0.8, -h), (r1 - 0.8, -h), (r1, -h + 1), (r1 - 0.7, 0), (r1, h - 1), (r1 - 0.8, h), (r0 + 0.8, h), (r0, h - 1), (r0 + 0.7, 0), (r0, -h + 1)], 128)
    return finito(ID, [(o, "gomma", GOMMA if not k else ((0.10, 0.07, 0.04), 0.0, 0.85))])


if __name__ == "__main__":
    genera(ID, crea)
