"""Cavo di selezione: dalla squadretta al rinvio sul cambio. In sede, in folle."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comandi import cavo_marce, genera  # noqa: E402

ID = "cavo_selezione"


def crea(variante="nuovo"):
    return cavo_marce(ID, "selezione", variante)


if __name__ == "__main__":
    genera(ID, crea)
