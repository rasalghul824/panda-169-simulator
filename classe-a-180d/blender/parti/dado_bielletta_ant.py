"""Dado della bielletta. z=0 = faccia d'appoggio, dado verso +Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import bielletta_ant as B  # noqa: E402
import minuteria as M  # noqa: E402

ID = "dado_bielletta_ant"

if __name__ == "__main__":
    M.genera(ID, lambda v: M.dado_flangia(ID, M.quote(ID), B.SPORGE))
