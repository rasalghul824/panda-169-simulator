"""Braccio del tergicristallo di guida. In sede, a riposo."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from minuteria import genera  # noqa: E402
from tergi_forme import braccio  # noqa: E402

ID = "braccio_tergicristallo_guida"


def crea(variante="nuovo"):
    return braccio(ID, "guida", variante != "nuovo")


if __name__ == "__main__":
    genera(ID, crea)
