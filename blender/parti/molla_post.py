"""Molla posteriore, cilindrica: stesso generatore dell'anteriore, con le quote di molla_post."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import molla_ant  # noqa: E402

ID = "molla_post"


def crea(variante="nuova"):
    return molla_ant.crea(variante, ID)


if __name__ == "__main__":
    molla_ant.genera(ID)
