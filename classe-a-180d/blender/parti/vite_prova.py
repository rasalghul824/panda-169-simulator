"""Vite M12 commerciale per il supporto di prova. z=0 = sotto la testa, gambo verso -Z. NON e' il bullone della ruota."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import minuteria as M  # noqa: E402

ID = "vite_prova"


def crea(variante="nuova"):
    return M.bullone(ID, M.quote(ID), 3.0)


if __name__ == "__main__":
    M.genera(ID, crea)
