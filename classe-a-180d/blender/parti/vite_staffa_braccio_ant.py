"""Vite della staffa del silent block dietro. z=0 = sotto la testa, gambo verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import minuteria as M  # noqa: E402

ID = "vite_staffa_braccio_ant"

if __name__ == "__main__":
    M.genera(ID, lambda v: M.bullone(ID, M.quote(ID), 4))
