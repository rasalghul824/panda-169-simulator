"""Dado del perno della sfera. z=0 = faccia sul montante, dado verso +Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import braccio_ant as B  # noqa: E402
import minuteria as M  # noqa: E402
import sospensione_ant as SO  # noqa: E402

ID = "dado_sfera_ant"

if __name__ == "__main__":
    M.genera(ID, lambda v: M.dado_flangia(ID, M.quote(ID), B.PUNTA - SO.POSTI["cono_sfera"][2]))
