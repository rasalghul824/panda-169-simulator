"""Vetro posteriore destro: scende girando sul suo arco. In sede, alzato."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import finito, genera, lastra_vetro, vetro, vetro_poly  # noqa: E402

ID = "vetro_porta_post"


def crea(variante="buono"):
    return finito(ID, [(lastra_vetro(vetro_poly("post")), "vetro", vetro())])


if __name__ == "__main__":
    genera(ID, crea)
