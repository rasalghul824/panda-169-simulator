"""Mezzo guscio di biella. Asse lungo X di Godot, dorso verso +Y (Z di Blender)."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import guscio  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "semicuscinetto_biella"


def crea(variante="nuovo"):
    q = quote(ID)
    return guscio(ID, q["diametro_esterno"] / 2, q["spessore"], q["larghezza"], variante != "nuovo")


if __name__ == "__main__":
    genera(ID, crea)
