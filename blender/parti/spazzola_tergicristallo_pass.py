"""Spazzola del passeggero. In sede, a riposo."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from minuteria import genera  # noqa: E402
from tergi_forme import spazzola  # noqa: E402

ID = "spazzola_tergicristallo_pass"


def crea(variante="nuova"):
    return spazzola(ID, "pass", variante != "nuova")


if __name__ == "__main__":
    genera(ID, crea)
