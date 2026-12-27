"""Tubo dal compressore al condensatore, con la presa di alta. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from clima_forme import tubo_mandata_clima  # noqa: E402
from minuteria import genera  # noqa: E402

ID = "tubo_mandata_clima"


def crea(variante="nuovo"):
    return tubo_mandata_clima(variante)


if __name__ == "__main__":
    genera(ID, crea)
