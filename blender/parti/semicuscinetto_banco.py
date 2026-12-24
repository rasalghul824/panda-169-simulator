"""Mezzo guscio di banco. Asse lungo X di Godot, dorso verso +Y (Z di Blender)."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, cilindro, rifinisci, sottrai  # noqa: E402
from motore import guscio  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "semicuscinetto_banco"


def crea(variante="nuovo"):
    q = quote(ID)
    o = guscio(ID, q["diametro_esterno"] / 2, q["spessore"], q["larghezza"], variante != "nuovo")
    # Foro dell'olio, dalla parte del canale: l'olio arriva da 26,6 gradi davanti alla verticale.
    a = math.radians(q["angolo_foro"])
    d = (0, math.sin(a), math.cos(a))
    sottrai(o, cilindro([c * 18 for c in d], [c * 32 for c in d], q["diametro_foro"] / 2, 24, 0.05))
    chiudi(o)
    rifinisci(o, 35)
    return o


if __name__ == "__main__":
    genera(ID, crea)
