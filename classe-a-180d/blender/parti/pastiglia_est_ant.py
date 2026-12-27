"""Pastiglia freno anteriore esterna: vedi pastiglia_int_ant.py."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import minuteria as M  # noqa: E402
import pastiglia_int_ant as P  # noqa: E402

ID = "pastiglia_est_ant"

if __name__ == "__main__":
    M.genera(ID, lambda v: P.crea(v, ID))
