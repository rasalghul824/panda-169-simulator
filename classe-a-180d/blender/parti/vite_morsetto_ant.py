"""Vite che stringe il montante attorno all'ammortizzatore. z=0 = sotto la testa, filetto a -Z."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402

ID = "vite_morsetto_ant"


def crea(variante="nuova"):
    return M.bullone(ID, M.quote(ID), 22, M.ZINCO if variante == "nuova" else ((0.35, 0.24, 0.16), 0.3, 0.8))


if __name__ == "__main__":
    M.genera(ID, crea)
