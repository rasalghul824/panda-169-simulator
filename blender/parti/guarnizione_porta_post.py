"""Guarnizione del vano della porta posteriore destra. In sede, sulla scocca; la sinistra la specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from guarnizioni import GOMMA_G, anello  # noqa: E402
from porte import finito, genera  # noqa: E402

ID = "guarnizione_porta_post"


def crea(variante="buona"):
    return finito(ID, [(anello("post", variante != "buona"), "gomma", GOMMA_G)], 40)


if __name__ == "__main__":
    genera(ID, crea)
